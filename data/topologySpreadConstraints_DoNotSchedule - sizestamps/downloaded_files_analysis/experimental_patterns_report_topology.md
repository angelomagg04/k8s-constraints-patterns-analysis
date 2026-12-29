# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes

- Focus analisi: **`topology`** (Topology Spread Constraints (topologySpreadConstraints))
- Modalità di generazione: **`no-ai`** (analisi deterministica locale)
- Generato: 2026-12-02T16:16:19.723204+00:00
- Cartella analisi: `C:\Users\super\OneDrive\Desktop\Kubernetes\benchmining\data\topologySpreadConstraints_DoNotSchedule - sizestamps\downloaded_files_analysis`

## 1. Copertura e qualità del dataset

- Repository nell'indice download: **573**
- Repository con almeno un file analizzato con successo: **435** (75.92% dell'indice)
- Repository con osservazioni pertinenti al focus `topology`: **286** (65.75% delle analizzate)
- Repository con almeno un pattern di scheduling generalizzabile (`topology`): **282** (64.83% delle analizzate)
- File analizzati: **435** (con osservazioni totali: **324**, pertinenti a `topology`: **286**, con pattern generalizzabili: **282**)
- Osservazioni estratte nel focus: **362** su **652** totali nel dataset (correzioni automatiche di family da parametri espliciti: **1**)
- File con errori di analisi registrati: **66**

> **Nota metodologica sulle frequenze:** ogni repository viene contata **al massimo una volta** per ciascun pattern atomico o profilo composto, indipendentemente dal numero di file o repliche nella stessa repository. Le percentuali principali usano come denominatore le repository analizzate con successo.

### Tipologia delle evidenze osservate

| Origine / Natura dell'evidenza | Repository uniche | Osservazioni |
|---|---:|---:|
| Configurazione statica concreta (non template/fixture) | 226 | 283 |
| File/valori Helm o HelmRelease | 146 | 192 |
| Contiene template non risolti (`{{ ... }}` / `$VAR`) | 9 | 9 |
| Esempio di documentazione o fixture/test (es. `antarctica-east1`) | 54 | 72 |
| Schema CRD (`openAPIV3Schema`) | 1 | 1 |

## 2. Pattern atomici ricorrenti — focus `topology` (soglia >= 2 repository)

| ID Canonico | Categoria | Descrizione | Repo uniche | Concrete | % analizzate | % su focus | % indice | File | Oss. |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `TSC:Hard:Hostname:maxSkew=1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=1) | 173 | 150 | 39.77% | 60.49% | 30.19% | 173 | 188 |
| `TSC:Hard:Zone:maxSkew=1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=1) | 83 | 58 | 19.08% | 29.02% | 14.49% | 83 | 99 |
| `TSC:Soft:Zone:maxSkew=1` | TopologySpreadConstraints | TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=1) | 19 | 16 | 4.37% | 6.64% | 3.32% | 19 | 23 |
| `TSC:Soft:Hostname:maxSkew=1` | TopologySpreadConstraints | TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=1) | 12 | 10 | 2.76% | 4.20% | 2.09% | 12 | 13 |
| `TSC:Hard:Hostname:maxSkew=>1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=>1) | 7 | 3 | 1.61% | 2.45% | 1.22% | 7 | 7 |
| `TSC:Hard:OtherKey:maxSkew=1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Segnaposto (color) (maxSkew=1) | 3 | 1 | 0.69% | 1.05% | 0.52% | 3 | 3 |
| `TSC:Hard:Templated` | TopologySpreadConstraints | TopologySpread Hard con parametri templated | 3 | 0 | 0.69% | 1.05% | 0.52% | 3 | 3 |
| `TSC:Hard:NodePoolOrCapacity:maxSkew=1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su NodePool/Capacità (karpenter.sh/capacity-type) (maxSkew=1) | 2 | 1 | 0.46% | 0.70% | 0.35% | 2 | 3 |
| `TSC:Hard:Region:maxSkew=1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Regione (topology.kubernetes.io/region) (maxSkew=1) | 2 | 2 | 0.46% | 0.70% | 0.35% | 2 | 2 |
| `TSC:Hard:Zone:maxSkew=>1` | TopologySpreadConstraints | TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=>1) | 2 | 2 | 0.46% | 0.70% | 0.35% | 2 | 2 |
| `TSC:Soft:Hostname:maxSkew=>1` | TopologySpreadConstraints | TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=>1) | 2 | 0 | 0.46% | 0.70% | 0.35% | 2 | 2 |
| `TSC:Soft:Zone:maxSkew=>1` | TopologySpreadConstraints | TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=>1) | 2 | 1 | 0.46% | 0.70% | 0.35% | 2 | 2 |

### 2.1 `TSC:Hard:Hostname:maxSkew=1` — TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=1)

- **Frequenza:** **173** repository uniche (39.77% analizzate, 30.19% indice); di cui **150** con valori statici concreti e **23** in template/fixture/doc.
- **File / Osservazioni:** 173 file, 188 osservazioni.
- **Workload/risorse osservate:** `Deployment` (42), `HelmRelease` (40), `Dragonfly` (21), `StatefulSet` (5), `Pod` (4), `Job` (3), `Etcd` (3), `EnvoyProxy` (2)
- **Modificatori e opzioni presenti:** `with_labelSelector` (144 repo), `no_visible_selector` (29 repo), `nodeTaintsPolicy=Honor` (19 repo), `matchLabelKeys` (15 repo), `minDomains=2` (4 repo), `nodeAffinityPolicy=Honor` (3 repo), `minDomains=1` (1 repo), `minDomains=3` (1 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (173 repo)
- **Valori `maxSkew`:** `1` (173 repo)
- **Valori `minDomains`:** `2` (4 repo), `1` (1 repo), `3` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Verificare il bilanciamento stretto per nodo e il blocco in Pending quando i pod superano la capacità di skew tra nodi.
  - *Topologia cluster:* Cluster multi-nodo con N nodi worker omogenei etichettati con `kubernetes.io/hostname` (es. N=3 o N=4).
  - *Trigger/Stress:* Portare le repliche a N+2 o drenare/cordonare 1 nodo lasciando skew > 1 rispetto a un nodo vuoto/indisponibile.
  - *Comportamento atteso:* Con tutti i nodi disponibili, i pod si distribuiscono uniformemente (differenza <= 1). Con nodi vincolati o capacita satura per skew, le repliche eccedenti restano Pending (FailedScheduling: didn't match pod topology spread constraints).
  - *Metriche:* Conteggio pod Running vs Pending, Distribuzione pod per nodo (skew max-min), Latenza di scheduling
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": "N + 2 (es. 5 repliche su 3 nodi, o test progressivo 1..N+2)",
  "topologySpreadConstraints": [
    {
      "maxSkew": 1,
      "topologyKey": "kubernetes.io/hostname",
      "whenUnsatisfiable": "DoNotSchedule",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

### 2.2 `TSC:Hard:Zone:maxSkew=1` — TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=1)

- **Frequenza:** **83** repository uniche (19.08% analizzate, 14.49% indice); di cui **58** con valori statici concreti e **25** in template/fixture/doc.
- **File / Osservazioni:** 83 file, 99 osservazioni.
- **Workload/risorse osservate:** `Deployment` (12), `StatefulSet` (4), `CephCluster` (3), `Pod` (2), `CephFilesystem` (1), `CrdbCluster` (1), `MPIJob` (1), `TiKVGroup` (1)
- **Modificatori e opzioni presenti:** `with_labelSelector` (53 repo), `no_visible_selector` (30 repo), `minDomains=2` (4 repo), `minDomains=3` (3 repo), `matchLabelKeys` (2 repo), `nodeTaintsPolicy=Honor` (2 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (73 repo), `zone` (8 repo), `failure-domain.beta.kubernetes.io/zone` (1 repo), `topology.exa.csi.ddn.com/zone` (1 repo)
- **Valori `maxSkew`:** `1` (83 repo)
- **Valori `minDomains`:** `2` (4 repo), `3` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare l'alta affidabilità multi-zona con vincolo rigido di bilanciamento tra zone di disponibilità.
  - *Topologia cluster:* Cluster suddiviso in Z=3 zone (`topology.kubernetes.io/zone`: zone-a, zone-b, zone-c), con 2 nodi per zona (6 nodi totali).
  - *Trigger/Stress:* Simulare il guasto o taint di tutti i nodi di `zone-c` mantenendo attive le repliche nelle altre due zone.
  - *Comportamento atteso:* Se una zona resta a 0 pod e le altre raggiungono 1 pod ciascuna, i nuovi pod oltre skew=1 restano Pending (a meno di usare `minDomains` o nodeTaintsPolicy).
  - *Metriche:* Pod per zona, Numero di pod Pending dopo guasto di zona, Impatto di minDomains / nodeTaintsPolicy
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 6,
  "topologySpreadConstraints": [
    {
      "maxSkew": 1,
      "topologyKey": "topology.kubernetes.io/zone",
      "whenUnsatisfiable": "DoNotSchedule",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

### 2.3 `TSC:Soft:Zone:maxSkew=1` — TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=1)

- **Frequenza:** **19** repository uniche (4.37% analizzate, 3.32% indice); di cui **16** con valori statici concreti e **3** in template/fixture/doc.
- **File / Osservazioni:** 19 file, 23 osservazioni.
- **Workload/risorse osservate:** `Deployment` (3), `StatefulSet` (1), `RabbitmqCluster` (1), `HelmRelease` (1)
- **Modificatori e opzioni presenti:** `no_visible_selector` (12 repo), `with_labelSelector` (7 repo), `matchLabelKeys` (1 repo), `minDomains=2` (1 repo), `nodeTaintsPolicy=Honor` (1 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (18 repo), `failure-domain.beta.kubernetes.io/zone` (1 repo)
- **Valori `maxSkew`:** `1` (19 repo)
- **Valori `minDomains`:** `2` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Misurare la capacità di best-effort balancing (`maxSkew=1`) quando il vincolo non blocca lo scheduling (`ScheduleAnyway`).
  - *Topologia cluster:* Cluster con 3 domini `topology.kubernetes.io/zone` di capacità asimmetrica (es. risorse libere diverse).
  - *Trigger/Stress:* Saturare CPU/RAM in uno dei domini e scalare il Deployment.
  - *Comportamento atteso:* Nessun pod resta Pending per skew: kube-scheduler penalizza via scoring il dominio sbilanciato ma posiziona comunque le repliche nei domini disponibili.
  - *Metriche:* Skew risultante sotto pressione risorse, Tempo di scheduling, 0 pod Pending per topology
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 6,
  "topologySpreadConstraints": [
    {
      "maxSkew": 1,
      "topologyKey": "topology.kubernetes.io/zone",
      "whenUnsatisfiable": "ScheduleAnyway",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

### 2.4 `TSC:Soft:Hostname:maxSkew=1` — TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=1)

- **Frequenza:** **12** repository uniche (2.76% analizzate, 2.09% indice); di cui **10** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 12 file, 13 osservazioni.
- **Workload/risorse osservate:** `CephCluster` (3), `Deployment` (2), `OpenRAG` (1), `StatefulSet` (1)
- **Modificatori e opzioni presenti:** `with_labelSelector` (7 repo), `no_visible_selector` (5 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (12 repo)
- **Valori `maxSkew`:** `1` (12 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Misurare la capacità di best-effort balancing (`maxSkew=1`) quando il vincolo non blocca lo scheduling (`ScheduleAnyway`).
  - *Topologia cluster:* Cluster con 3 domini `kubernetes.io/hostname` di capacità asimmetrica (es. risorse libere diverse).
  - *Trigger/Stress:* Saturare CPU/RAM in uno dei domini e scalare il Deployment.
  - *Comportamento atteso:* Nessun pod resta Pending per skew: kube-scheduler penalizza via scoring il dominio sbilanciato ma posiziona comunque le repliche nei domini disponibili.
  - *Metriche:* Skew risultante sotto pressione risorse, Tempo di scheduling, 0 pod Pending per topology
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 6,
  "topologySpreadConstraints": [
    {
      "maxSkew": 1,
      "topologyKey": "kubernetes.io/hostname",
      "whenUnsatisfiable": "ScheduleAnyway",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

### 2.5 `TSC:Hard:Hostname:maxSkew=>1` — TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=>1)

- **Frequenza:** **7** repository uniche (1.61% analizzate, 1.22% indice); di cui **3** con valori statici concreti e **4** in template/fixture/doc.
- **File / Osservazioni:** 7 file, 7 osservazioni.
- **Workload/risorse osservate:** `Pod` (1), `Deployment` (1), `HelmRelease` (1)
- **Modificatori e opzioni presenti:** `with_labelSelector` (5 repo), `no_visible_selector` (2 repo), `matchLabelKeys` (1 repo), `minDomains=10000` (1 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (7 repo)
- **Valori `maxSkew`:** `2` (5 repo), `10` (1 repo), `3` (1 repo)
- **Valori `minDomains`:** `10000` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:Hostname:maxSkew=>1` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "maxSkew": 10,
  "minDomains": 10000,
  "topologyKey": "kubernetes.io/hostname",
  "whenUnsatisfiable": "DoNotSchedule",
  "labelSelector": {
    "matchLabels": {
      "topology": "blue"
    }
  }
}
```

### 2.6 `TSC:Hard:OtherKey:maxSkew=1` — TopologySpread DoNotSchedule su Segnaposto (color) (maxSkew=1)

- **Frequenza:** **3** repository uniche (0.69% analizzate, 0.52% indice); di cui **1** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 3 file, 3 osservazioni.
- **Workload/risorse osservate:** `ClusterResourcePlacement` (2)
- **Modificatori e opzioni presenti:** `no_visible_selector` (3 repo)
- **Valori `topologyKey`:** `color` (2 repo)
- **Valori `maxSkew`:** `1` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:OtherKey:maxSkew=1` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "maxSkew": 1,
  "topologyKey": "color",
  "whenUnsatisfiable": "DoNotSchedule"
}
```

### 2.7 `TSC:Hard:Templated` — TopologySpread Hard con parametri templated

- **Frequenza:** **3** repository uniche (0.69% analizzate, 0.52% indice); di cui **0** con valori statici concreti e **3** in template/fixture/doc.
- **File / Osservazioni:** 3 file, 3 osservazioni.
- **Modificatori e opzioni presenti:** `with_labelSelector` (2 repo), `no_visible_selector` (1 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (2 repo), `{{ default "topology.kubernetes.io/zone" .Values.topologySpreadConstraints.topologyKey }}` (1 repo)
- **Valori `maxSkew`:** `{{ $.Values.MAX_SKEW }}` (1 repo), `{{ default 1 .Values.topologySpreadConstraints.maxSkew }}` (1 repo), `{{ required "Number of replicas" .Values.podmonTest.replicas }}` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:Templated` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "topologySpreadConstraints": [
    {
      "maxSkew": "{{ required \"Number of replicas\" .Values.podmonTest.replicas }}",
      "topologyKey": "kubernetes.io/hostname",
      "whenUnsatisfiable": "DoNotSchedule",
      "labelSelector": {
        "matchLabels": {
          "affinity": "affinity"
        }
      }
    }
  ]
}
```

### 2.8 `TSC:Hard:NodePoolOrCapacity:maxSkew=1` — TopologySpread DoNotSchedule su NodePool/Capacità (karpenter.sh/capacity-type) (maxSkew=1)

- **Frequenza:** **2** repository uniche (0.46% analizzate, 0.35% indice); di cui **1** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 3 osservazioni.
- **Modificatori e opzioni presenti:** `no_visible_selector` (1 repo), `with_labelSelector` (1 repo)
- **Valori `topologyKey`:** `cloud.google.com/gke-nodepool` (1 repo), `karpenter.sh/capacity-type` (1 repo)
- **Valori `maxSkew`:** `1` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:NodePoolOrCapacity:maxSkew=1` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "maxSkew": 1,
  "topologyKey": "karpenter.sh/capacity-type",
  "whenUnsatisfiable": "DoNotSchedule",
  "labelSelector": {
    "matchLabels": null
  }
}
```

### 2.9 `TSC:Hard:Region:maxSkew=1` — TopologySpread DoNotSchedule su Regione (topology.kubernetes.io/region) (maxSkew=1)

- **Frequenza:** **2** repository uniche (0.46% analizzate, 0.35% indice); di cui **2** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Workload/risorse osservate:** `Deployment` (1)
- **Modificatori e opzioni presenti:** `with_labelSelector` (2 repo)
- **Valori `topologyKey`:** `failure-domain.beta.kubernetes.io/region` (1 repo), `topology.kubernetes.io/region` (1 repo)
- **Valori `maxSkew`:** `1` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:Region:maxSkew=1` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "whenUnsatisfiable": "DoNotSchedule",
  "topologyKey_tier": "Region",
  "maxSkew_bucket": "1"
}
```

### 2.10 `TSC:Hard:Zone:maxSkew=>1` — TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=>1)

- **Frequenza:** **2** repository uniche (0.46% analizzate, 0.35% indice); di cui **2** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Modificatori e opzioni presenti:** `no_visible_selector` (1 repo), `with_labelSelector` (1 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (2 repo)
- **Valori `maxSkew`:** `2` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `TSC:Hard:Zone:maxSkew=>1` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "maxSkew": 2,
  "topologyKey": "topology.kubernetes.io/zone",
  "whenUnsatisfiable": "DoNotSchedule",
  "labelSelector": {
    "matchLabels": {
      "app": "istio-gateway"
    }
  }
}
```

### 2.11 `TSC:Soft:Hostname:maxSkew=>1` — TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=>1)

- **Frequenza:** **2** repository uniche (0.46% analizzate, 0.35% indice); di cui **0** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Modificatori e opzioni presenti:** `with_labelSelector` (2 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (2 repo)
- **Valori `maxSkew`:** `2` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Misurare la capacità di best-effort balancing (`maxSkew=2`) quando il vincolo non blocca lo scheduling (`ScheduleAnyway`).
  - *Topologia cluster:* Cluster con 3 domini `kubernetes.io/hostname` di capacità asimmetrica (es. risorse libere diverse).
  - *Trigger/Stress:* Saturare CPU/RAM in uno dei domini e scalare il Deployment.
  - *Comportamento atteso:* Nessun pod resta Pending per skew: kube-scheduler penalizza via scoring il dominio sbilanciato ma posiziona comunque le repliche nei domini disponibili.
  - *Metriche:* Skew risultante sotto pressione risorse, Tempo di scheduling, 0 pod Pending per topology
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 8,
  "topologySpreadConstraints": [
    {
      "maxSkew": 2,
      "topologyKey": "kubernetes.io/hostname",
      "whenUnsatisfiable": "ScheduleAnyway",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

### 2.12 `TSC:Soft:Zone:maxSkew=>1` — TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=>1)

- **Frequenza:** **2** repository uniche (0.46% analizzate, 0.35% indice); di cui **1** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Modificatori e opzioni presenti:** `no_visible_selector` (1 repo), `with_labelSelector` (1 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (2 repo)
- **Valori `maxSkew`:** `2` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Misurare la capacità di best-effort balancing (`maxSkew=2`) quando il vincolo non blocca lo scheduling (`ScheduleAnyway`).
  - *Topologia cluster:* Cluster con 3 domini `topology.kubernetes.io/zone` di capacità asimmetrica (es. risorse libere diverse).
  - *Trigger/Stress:* Saturare CPU/RAM in uno dei domini e scalare il Deployment.
  - *Comportamento atteso:* Nessun pod resta Pending per skew: kube-scheduler penalizza via scoring il dominio sbilanciato ma posiziona comunque le repliche nei domini disponibili.
  - *Metriche:* Skew risultante sotto pressione risorse, Tempo di scheduling, 0 pod Pending per topology
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 8,
  "topologySpreadConstraints": [
    {
      "maxSkew": 2,
      "topologyKey": "topology.kubernetes.io/zone",
      "whenUnsatisfiable": "ScheduleAnyway",
      "labelSelector": {
        "matchLabels": {
          "app": "<workload-name>"
        }
      }
    }
  ]
}
```

## 3. Profili composti ricorrenti che coinvolgono `topology` (combinazioni multi-vincolo nello stesso file)

Questi profili catturano come i vincoli vengono **combinati insieme** su un singolo workload o manifest, elemento essenziale per generare scenari sperimentali realistici non isolati.

| Profilo | Combinazione di pattern atomici | Repo uniche | Concrete | % analizzate | % indice | File |
|---|---|---:|---:|---:|---:|---:|
| `PROFILE-01` | `Priority:Assign:system-cluster-critical` + `TSC:Hard:Hostname:maxSkew=1` | 11 | 10 | 2.53% | 1.92% | 11 |
| `PROFILE-02` | `NodeAff:Required:NodePoolOrInstance` + `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `TSC:Hard:Zone:maxSkew=1` | 6 | 6 | 1.38% | 1.05% | 6 |
| `PROFILE-03` | `PodAntiAff:Required:Hostname` + `TSC:Hard:Zone:maxSkew=1` | 6 | 5 | 1.38% | 1.05% | 6 |
| `PROFILE-04` | `TSC:Hard:Zone:maxSkew=1` + `TSC:Soft:Hostname:maxSkew=1` | 6 | 5 | 1.38% | 1.05% | 6 |
| `PROFILE-05` | `NodeAff:Required:ControlPlaneOrRole` + `TSC:Hard:Hostname:maxSkew=1` | 5 | 5 | 1.15% | 0.87% | 5 |
| `PROFILE-06` | `NodeAff:Required:CustomLabel` + `TSC:Hard:Zone:maxSkew=1` | 5 | 4 | 1.15% | 0.87% | 5 |
| `PROFILE-07` | `PodAntiAff:Required:Hostname` + `TSC:Hard:Hostname:maxSkew=1` | 5 | 3 | 1.15% | 0.87% | 5 |
| `PROFILE-08` | `TSC:Hard:Hostname:maxSkew=1` + `TSC:Soft:Zone:maxSkew=1` | 4 | 4 | 0.92% | 0.70% | 4 |
| `PROFILE-09` | `Priority:Assign:custom-high` + `TSC:Hard:Hostname:maxSkew=1` | 3 | 3 | 0.69% | 0.52% | 3 |
| `PROFILE-10` | `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:ArchOrOS` + `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Hostname:maxSkew=>1` | 2 | 0 | 0.46% | 0.35% | 2 |
| `PROFILE-11` | `NodeAff:Required:ZoneOrRegion` + `TSC:Hard:Zone:maxSkew=1` | 2 | 0 | 0.46% | 0.35% | 2 |
| `PROFILE-12` | `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Hostname:maxSkew=1` | 2 | 2 | 0.46% | 0.35% | 2 |
| `PROFILE-13` | `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Zone:maxSkew=1` | 2 | 1 | 0.46% | 0.35% | 2 |
| `PROFILE-14` | `Priority:Assign:unspecified` + `TSC:Hard:Hostname:maxSkew=1` | 2 | 1 | 0.46% | 0.35% | 2 |
| `PROFILE-15` | `TSC:Hard:Zone:maxSkew=1` + `TSC:Soft:Zone:maxSkew=1` | 2 | 2 | 0.46% | 0.35% | 2 |

### PROFILE-01: Priority:Assign:system-cluster-critical + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **11** repository (2.53% analizzate), 11 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-02: NodeAff:Required:NodePoolOrInstance + PodAntiAff:Required:Hostname + Priority:Assign:system-cluster-critical + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **6** repository (1.38% analizzate), 6 file.
- **Sintesi interazione:** Modello HA a due livelli: esclusione stretta per nodo (podAntiAffinity required) + bilanciamento rigido tra zone (topologySpreadConstraints); Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-03: PodAntiAff:Required:Hostname + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **6** repository (1.38% analizzate), 6 file.
- **Sintesi interazione:** Modello HA a due livelli: esclusione stretta per nodo (podAntiAffinity required) + bilanciamento rigido tra zone (topologySpreadConstraints)
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-04: TSC:Hard:Zone:maxSkew=1 + TSC:Soft:Hostname:maxSkew=1

- **Frequenza:** **6** repository (1.38% analizzate), 6 file.
- **Sintesi interazione:** Spread rigido su zona + spread preferenziale su hostname (garanzia multi-AZ senza bloccare su singolo nodo)
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-05: NodeAff:Required:ControlPlaneOrRole + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **5** repository (1.15% analizzate), 5 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-06: NodeAff:Required:CustomLabel + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **5** repository (1.15% analizzate), 5 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-07: PodAntiAff:Required:Hostname + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **5** repository (1.15% analizzate), 5 file.
- **Sintesi interazione:** Ridondanza difensiva: podAntiAffinity required + topologySpreadConstraints hard su hostname
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-08: TSC:Hard:Hostname:maxSkew=1 + TSC:Soft:Zone:maxSkew=1

- **Frequenza:** **4** repository (0.92% analizzate), 4 file.
- **Sintesi interazione:** Spread rigido su hostname + spread preferenziale su zona (tolleranza ai guasti di nodo, bilanciamento elastico tra AZ)
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-09: Priority:Assign:custom-high + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **3** repository (0.69% analizzate), 3 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-10: NodeAff:Preferred:CustomLabel + NodeAff:Required:ArchOrOS + PodAntiAff:Preferred:Hostname + TSC:Hard:Hostname:maxSkew=>1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Spread hard combinato con podAntiAffinity preferenziale per ulteriore dispersione in fase di Score; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-11: NodeAff:Required:ZoneOrRegion + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-12: PodAntiAff:Preferred:Hostname + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Spread hard combinato con podAntiAffinity preferenziale per ulteriore dispersione in fase di Score
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-13: PodAntiAff:Preferred:Hostname + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Spread hard combinato con podAntiAffinity preferenziale per ulteriore dispersione in fase di Score
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-14: Priority:Assign:unspecified + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-15: TSC:Hard:Zone:maxSkew=1 + TSC:Soft:Zone:maxSkew=1

- **Frequenza:** **2** repository (0.46% analizzate), 2 file.
- **Sintesi interazione:** Coesistenza di regole hard e soft su zona nello stesso manifest/chart (es. componenti critiche vs accessorie)
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### Archetipi macro di co-occorrenza (varianti accorpate per tipo di vincolo)

| Archetipo multi-vincolo | Repo uniche | % analizzate | File |
|---|---:|---:|---:|
| `Priority:Assign:system-cluster-critical` + `TSC:Hard:Hostname` | 11 | 2.53% | 11 |
| `TSC:Hard:Zone` + `TSC:Soft:Hostname` | 7 | 1.61% | 7 |
| `NodeAff:Required:NodePoolOrInstance` + `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `TSC:Hard:Zone` | 6 | 1.38% | 6 |
| `PodAntiAff:Required:Hostname` + `TSC:Hard:Zone` | 6 | 1.38% | 6 |
| `NodeAff:Required:ControlPlaneOrRole` + `TSC:Hard:Hostname` | 5 | 1.15% | 5 |
| `NodeAff:Required:CustomLabel` + `TSC:Hard:Zone` | 5 | 1.15% | 5 |
| `PodAntiAff:Required:Hostname` + `TSC:Hard:Hostname` | 5 | 1.15% | 5 |
| `TSC:Hard:Hostname` + `TSC:Soft:Zone` | 4 | 0.92% | 4 |
| `Priority:Assign:custom-high` + `TSC:Hard:Hostname` | 3 | 0.69% | 3 |
| `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:ArchOrOS` + `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Hostname` | 2 | 0.46% | 2 |
| `NodeAff:Required:ZoneOrRegion` + `TSC:Hard:Zone` | 2 | 0.46% | 2 |
| `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Hostname` | 2 | 0.46% | 2 |
| `PodAntiAff:Preferred:Hostname` + `TSC:Hard:Zone` | 2 | 0.46% | 2 |
| `Priority:Assign:unspecified` + `TSC:Hard:Hostname` | 2 | 0.46% | 2 |
| `TSC:Hard:Zone` + `TSC:Soft:Zone` | 2 | 0.46% | 2 |

## 4. Pattern rari (< 2 repository) o non generalizzabili

| ID Canonico | Categoria | Generalizzabile | Repo uniche | Osservazioni |
|---|---|---|---:|---:|
| `TSC:Other:IncompleteOrCRD` | TopologySpreadConstraints | No (CRD/incompleto) | 4 | 4 |
| `Combined:MultiConstraintWrapper` | CombinedDeclaration | No (CRD/incompleto) | 3 | 3 |
| `TSC:Hard:OSOrArch:maxSkew=1` | TopologySpreadConstraints | Sì | 1 | 2 |
| `TSC:Hard:CustomKey:maxSkew=1` | TopologySpreadConstraints | Sì | 1 | 1 |
| `TSC:Hard:CustomKey:maxSkew=>1` | TopologySpreadConstraints | Sì | 1 | 1 |
| `TSC:Hard:OtherKey:maxSkew=>1` | TopologySpreadConstraints | Sì | 1 | 1 |
| `TSC:Soft:NodePoolOrCapacity:maxSkew=1` | TopologySpreadConstraints | Sì | 1 | 1 |
| `TSC:Soft:NodePoolOrCapacity:maxSkew=>1` | TopologySpreadConstraints | Sì | 1 | 1 |
| `TSC:Soft:Region:maxSkew=1` | TopologySpreadConstraints | Sì | 1 | 1 |

## 5. Limiti dell'analisi e avvertenze sperimentali

- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.
- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata (es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.
- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.
