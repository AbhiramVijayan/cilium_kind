# Cilium Kind Cluster

This repository contains a simple Kind cluster configuration for running Kubernetes with Cilium as the CNI.

## Prerequisites

Make sure the following tools are installed:

* Docker
* Kind
* kubectl
* Cilium CLI

## Create the Cluster

Run the following command:

```bash
kind create cluster --config kind-config.yaml
```

> Replace `kind-config.yaml` with your configuration file name if it is different.

## Verify the Cluster

Check that the cluster is running:

```bash
kubectl get nodes
```

Expected output:

* 1 Control Plane node
* 1 Worker node

## Install Cilium

Install Cilium with:

```bash
cilium install
```

Wait for Cilium to become ready:

```bash
cilium status --wait
```

## Verify

Check the cluster nodes:

```bash
kubectl get nodes
```

Check Cilium status:

```bash
cilium status
```

List Cilium pods:

```bash
kubectl get pods -n kube-system
```

## Delete the Cluster

When you're finished, delete the cluster:

```bash
kind delete cluster --name cilium-cluster
```
