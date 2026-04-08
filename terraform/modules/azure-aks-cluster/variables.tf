variable "cluster_name" {
  description = "AKS cluster name (also used as Key Vault prefix)"
  type        = string
  default     = "poc-aks"
}

variable "resource_group_name" {
  description = "Azure resource group name"
  type        = string
  default     = "poc-infra-rg"
}

variable "location" {
  description = "Azure region"
  type        = string
  default     = "uksouth"
}

variable "kubernetes_version" {
  description = "AKS Kubernetes version"
  type        = string
  default     = "1.29"
}

variable "vnet_address_space" {
  description = "VNet address space CIDR"
  type        = string
  default     = "10.1.0.0/16"
}

variable "aks_subnet_cidr" {
  description = "Subnet CIDR for AKS node pool"
  type        = string
  default     = "10.1.1.0/24"
}

variable "node_count" {
  description = "Number of nodes in the default node pool"
  type        = number
  default     = 3
}

variable "node_vm_size" {
  description = "VM size for AKS nodes"
  type        = string
  default     = "Standard_D4s_v3"
}

variable "tags" {
  description = "Common resource tags"
  type        = map(string)
  default = {
    ManagedBy   = "Terraform"
    Environment = "poc"
    Project     = "proactive-infra-architect"
  }
}
