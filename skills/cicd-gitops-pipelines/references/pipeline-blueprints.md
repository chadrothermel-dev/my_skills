# Production Pipeline Blueprints

Complete YAML blueprints referenced by `cicd-gitops-pipelines/SKILL.md`. Pin third-party actions to full commit SHAs in production workflows.

---

## 1. Azure DevOps Multi-Stage Terraform Pipeline

```yaml
name: $(BuildDefinitionName)_$(SourceBranchName)_$(Date:yyyyMMdd)$(Rev:.r)

trigger:
  branches:
    include:
      - main
  paths:
    include:
      - terraform/*

pr:
  branches:
    include:
      - main
  paths:
    include:
      - terraform/*

variables:
  - group: global-infrastructure-vars
  - name: tf_working_dir
    value: '$(System.DefaultWorkingDirectory)/terraform'
  - name: service_connection
    value: 'az-oidc-prod-spn'

pool:
  name: 'Enterprise-Linux-VMSS'

stages:
  - stage: Validate
    displayName: 'Lint & Security Scan'
    jobs:
      - job: StaticAnalysis
        displayName: 'Static Analysis'
        steps:
          - script: terraform fmt -check -recursive
            displayName: 'Terraform Format Check'
            workingDirectory: ${{ variables.tf_working_dir }}

          - script: tflint --init && tflint
            displayName: 'TFLint'
            workingDirectory: ${{ variables.tf_working_dir }}

          - script: |
              pip install --quiet checkov
              checkov -d . --framework terraform --output cli
            displayName: 'Checkov Security Scan'
            workingDirectory: ${{ variables.tf_working_dir }}

  - stage: Plan
    displayName: 'Terraform Plan'
    dependsOn: Validate
    condition: succeeded()
    jobs:
      - job: TerraformPlan
        displayName: 'Terraform Plan'
        steps:
          - task: AzureCLI@2
            displayName: 'Terraform Init & Plan'
            inputs:
              azureSubscription: ${{ variables.service_connection }}
              scriptType: bash
              scriptLocation: inlineScript
              addSpnToEnvironment: true
              workingDirectory: ${{ variables.tf_working_dir }}
              inlineScript: |
                export ARM_CLIENT_ID=$servicePrincipalId
                export ARM_OIDC_TOKEN=$idToken
                export ARM_TENANT_ID=$tenantId
                export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
                export ARM_USE_OIDC=true

                terraform init
                terraform plan -out=tfplan

          # The plan file can contain secrets: restrict artifact access/retention.
          - publish: ${{ variables.tf_working_dir }}/tfplan
            artifact: tfplan

  - stage: Apply
    displayName: 'Terraform Apply'
    dependsOn: Plan
    condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))
    jobs:
      - deployment: TerraformApply
        displayName: 'Terraform Apply'
        environment: 'Production-Infrastructure'
        strategy:
          runOnce:
            deploy:
              steps:
                - checkout: self
                - download: current
                  artifact: tfplan

                - task: AzureCLI@2
                  displayName: 'Terraform Apply'
                  inputs:
                    azureSubscription: ${{ variables.service_connection }}
                    scriptType: bash
                    scriptLocation: inlineScript
                    addSpnToEnvironment: true
                    workingDirectory: ${{ variables.tf_working_dir }}
                    inlineScript: |
                      export ARM_CLIENT_ID=$servicePrincipalId
                      export ARM_OIDC_TOKEN=$idToken
                      export ARM_TENANT_ID=$tenantId
                      export ARM_SUBSCRIPTION_ID=$(az account show --query id -o tsv)
                      export ARM_USE_OIDC=true

                      terraform init
                      cp $(Pipeline.Workspace)/tfplan/tfplan .
                      terraform apply -auto-approve tfplan
```

---

## 2. GitHub Actions Ansible Playbook Deployment

```yaml
name: Ansible Infrastructure Config

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: false

permissions:
  id-token: write
  contents: read

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - name: Run ansible-lint
        # ansible/ansible-lint-action is archived; the action now lives in ansible/ansible-lint.
        run: |
          pip install --quiet ansible-lint
          ansible-lint playbooks/

  check_mode:
    needs: lint
    runs-on: [self-hosted, enterprise-network]
    steps:
      - uses: actions/checkout@v4

      - name: Azure Login (OIDC)
        uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}

      - name: Retrieve SSH Key from KeyVault
        run: |
          az keyvault secret show --vault-name my-ent-kv --name ansible-ssh-key --query value -o tsv > ssh_key.pem
          chmod 600 ssh_key.pem

      - name: Run Ansible Playbook (Check Mode)
        env:
          ANSIBLE_HOST_KEY_CHECKING: "True"   # populate known_hosts from a trusted source; never disable in production
        run: |
          ansible-playbook -i inventory/azure_rm.yaml playbooks/site.yaml --private-key ssh_key.pem --check

      - name: Cleanup Secrets
        if: always()
        run: rm -f ssh_key.pem

  apply:
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    needs: check_mode
    runs-on: [self-hosted, enterprise-network]
    environment: Production
    steps:
      - uses: actions/checkout@v4

      - name: Azure Login (OIDC)
        uses: azure/login@v2
        with:
          client-id: ${{ secrets.AZURE_CLIENT_ID }}
          tenant-id: ${{ secrets.AZURE_TENANT_ID }}
          subscription-id: ${{ secrets.AZURE_SUBSCRIPTION_ID }}

      - name: Retrieve SSH Key
        run: |
          az keyvault secret show --vault-name my-ent-kv --name ansible-ssh-key --query value -o tsv > ssh_key.pem
          chmod 600 ssh_key.pem

      - name: Run Ansible Playbook (Apply)
        env:
          ANSIBLE_HOST_KEY_CHECKING: "True"   # populate known_hosts from a trusted source; never disable in production
        run: |
          ansible-playbook -i inventory/azure_rm.yaml playbooks/site.yaml --private-key ssh_key.pem

      - name: Cleanup Secrets
        if: always()
        run: rm -f ssh_key.pem
```

---

## 3. PowerShell Module CI/CD Pipeline

```yaml
name: PowerShell Enterprise Module Build

on:
  push:
    branches: [ "main" ]
  pull_request:
    branches: [ "main" ]

jobs:
  test_and_build:
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4

      - name: Install PSScriptAnalyzer
        shell: pwsh
        run: Install-Module -Name PSScriptAnalyzer -Force -Scope CurrentUser

      - name: Run ScriptAnalyzer
        shell: pwsh
        run: |
          $results = Invoke-ScriptAnalyzer -Path ./src -Recurse
          if ($results | Where-Object Severity -eq 'Error') {
              Write-Error "PSScriptAnalyzer found errors."
              exit 1
          }

      - name: Run Pester Tests
        shell: pwsh
        run: |
          Install-Module -Name Pester -Force -SkipPublisherCheck -Scope CurrentUser
          $config = New-PesterConfiguration
          $config.Run.Path = "./tests"
          $config.TestResult.Enabled = $true
          $config.TestResult.OutputFormat = "NUnitXml"
          $config.TestResult.OutputPath = "test-results.xml"
          Invoke-Pester -Configuration $config

      - name: Publish Test Results
        uses: actions/upload-artifact@v4
        with:
          name: pester-results
          path: test-results.xml

  publish:
    if: github.ref == 'refs/heads/main' && github.event_name == 'push'
    needs: test_and_build
    runs-on: windows-latest
    steps:
      - uses: actions/checkout@v4

      - name: Publish to Internal PSRepository
        shell: pwsh
        env:
          NUGET_API_KEY: ${{ secrets.INTERNAL_NUGET_API_KEY }}
        run: |
          # Exception to zero-static-credentials: most NuGet feeds still need an API key.
          # Scope it push-only, store it as a protected environment secret, rotate it, and prefer
          # an identity-based feed (e.g., Azure Artifacts with federated auth) where possible.
          Register-PSResourceRepository -Name "InternalGallery" -Uri "https://nuget.contoso.com/v3/index.json" -Trusted
          Publish-PSResource -Path ./src/MyEnterpriseModule -Repository "InternalGallery" -ApiKey $env:NUGET_API_KEY
```
