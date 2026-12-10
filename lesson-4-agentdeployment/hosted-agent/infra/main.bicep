targetScope = 'subscription'

@minLength(1)
@maxLength(64)
@description('Environment name; use only letters, numbers and hyphens.')
param environmentName string

@minLength(1)
@maxLength(90)
@description('Name of the dedicated resource group for the registry')
param resourceGroupName string

@description('Location for the resource group and registry')
param location string

@description('ACR SKU')
@allowed(['Basic', 'Standard', 'Premium'])
param acrSku string = 'Basic'

// Unique suffix for globally unique names
var uniqueSuffix = uniqueString(subscription().subscriptionId, resourceGroupName)
// ACR names must be alphanumeric only (no hyphens), 5-50 chars
var acrPrefix = take(replace(environmentName, '-', ''), 35)
var acrName = 'cr${acrPrefix}${uniqueSuffix}'

// Tags
var tags = {
  'azd-env-name': environmentName
}

// Resource Group
resource rg 'Microsoft.Resources/resourceGroups@2024-03-01' = {
  name: resourceGroupName
  location: location
  tags: tags
}

module acr 'acr.bicep' = {
  name: 'acr-deployment'
  scope: rg
  params: {
    acrName: acrName
    location: location
    sku: acrSku
    tags: tags
  }
}

output AZURE_CONTAINER_REGISTRY_NAME string = acr.outputs.acrName
output AZURE_CONTAINER_REGISTRY_ENDPOINT string = acr.outputs.acrLoginServer
output AZURE_RESOURCE_GROUP string = rg.name
