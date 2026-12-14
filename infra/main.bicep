// Azure infrastructure for the AI agent demo — parameters only, no secrets.
// Deploys a Linux App Service Plan + Web App, a Key Vault, Application
// Insights, and a Storage account. Nothing here calls a live AI service;
// the app itself runs hash-based demo retrieval with no API keys.

@description('Azure region for all resources.')
param location string = resourceGroup().location

@description('Base name for resources (a unique suffix is appended).')
param appName string = 'azure-ai-agent-demo'

@description('App Service Plan SKU.')
param planSku string = 'B1'

@description('Python runtime for the Web App.')
param pythonVersion string = 'PYTHON|3.12'

var suffix = uniqueString(resourceGroup().id)
var planName = '${appName}-plan-${suffix}'
var webAppName = '${appName}-${suffix}'
var keyVaultName = '${appName}-kv-${suffix}'
var appInsightsName = '${appName}-ai-${suffix}'
var storageName = toLower('${replace(appName, '-', '')}st${suffix}')

resource plan 'Microsoft.Web/serverfarms@2023-12-01' = {
  name: planName
  location: location
  kind: 'linux'
  sku: {
    name: planSku
  }
  properties: {
    reserved: true
  }
}

resource appInsights 'Microsoft.Insights/components@2020-02-02' = {
  name: appInsightsName
  location: location
  kind: 'web'
  properties: {
    Application_Type: 'web'
  }
}

resource keyVault 'Microsoft.KeyVault/vaults@2023-07-01' = {
  name: keyVaultName
  location: location
  properties: {
    tenantId: subscription().tenantId
    sku: {
      family: 'A'
      name: 'standard'
    }
    enableRbacAuthorization: true
  }
}

resource storage 'Microsoft.Storage/storageAccounts@2023-05-01' = {
  name: storageName
  location: location
  kind: 'StorageV2'
  sku: {
    name: 'Standard_LRS'
  }
}

resource webApp 'Microsoft.Web/sites@2023-12-01' = {
  name: webAppName
  location: location
  kind: 'app,linux'
  properties: {
    serverFarmId: plan.id
    siteConfig: {
      linuxFxVersion: pythonVersion
      appSettings: [
        {
          name: 'APPINSIGHTS_INSTRUMENTATIONKEY'
          value: appInsights.properties.InstrumentationKey
        }
        {
          name: 'KEY_VAULT_NAME'
          value: keyVault.name
        }
      ]
    }
  }
}

output webAppName string = webApp.name
output webAppUrl string = 'https://${webApp.properties.defaultHostName}'
output keyVaultName string = keyVault.name
