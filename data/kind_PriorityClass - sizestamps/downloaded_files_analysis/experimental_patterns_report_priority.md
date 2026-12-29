# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes

- Focus analisi: **`priority`** (PriorityClass (priorityClassName, PriorityClass))
- Modalità di generazione: **`no-ai`** (analisi deterministica locale)
- Generato: 2026-12-02T17:33:33.714322+00:00
- Cartella analisi: `C:\Users\super\OneDrive\Desktop\Kubernetes\benchmining\data\kind_PriorityClass - sizestamps\downloaded_files_analysis`

## 1. Copertura e qualità del dataset

- Repository nell'indice download: **308**
- Repository con almeno un file analizzato con successo: **279** (90.58% dell'indice)
- Repository con osservazioni pertinenti al focus `priority`: **249** (89.25% delle analizzate)
- Repository con almeno un pattern di scheduling generalizzabile (`priority`): **249** (89.25% delle analizzate)
- File analizzati: **279** (con osservazioni totali: **250**, pertinenti a `priority`: **249**, con pattern generalizzabili: **249**)
- Osservazioni estratte nel focus: **390** su **424** totali nel dataset (correzioni automatiche di family da parametri espliciti: **0**)
- File con errori di analisi registrati: **21**

> **Nota metodologica sulle frequenze:** ogni repository viene contata **al massimo una volta** per ciascun pattern atomico o profilo composto, indipendentemente dal numero di file o repliche nella stessa repository. Le percentuali principali usano come denominatore le repository analizzate con successo.

### Tipologia delle evidenze osservate

| Origine / Natura dell'evidenza | Repository uniche | Osservazioni |
|---|---:|---:|
| Configurazione statica concreta (non template/fixture) | 208 | 339 |
| File/valori Helm o HelmRelease | 74 | 85 |
| Contiene template non risolti (`{{ ... }}` / `$VAR`) | 30 | 32 |
| Esempio di documentazione o fixture/test (es. `antarctica-east1`) | 12 | 19 |

## 2. Pattern atomici ricorrenti — focus `priority` (soglia >= 2 repository)

| ID Canonico | Categoria | Descrizione | Repo uniche | Concrete | % analizzate | % su focus | % indice | File | Oss. |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `Priority:Def:PreemptLowerPriority` | PriorityClass | Definizione PriorityClass standard (PreemptLowerPriority) | 227 | 187 | 81.36% | 91.16% | 73.70% | 227 | 276 |
| `Priority:Def:NonPreempting` | PriorityClass | Definizione PriorityClass senza preemption (Never) | 24 | 23 | 8.60% | 9.64% | 7.79% | 24 | 36 |
| `Priority:Assign:custom-high` | PriorityClass | Assegnazione PriorityClass (Classe custom alta priorità) | 18 | 16 | 6.45% | 7.23% | 5.84% | 18 | 24 |
| `Priority:Def:GlobalDefault` | PriorityClass | Definizione PriorityClass globalDefault=true | 16 | 16 | 5.73% | 6.43% | 5.19% | 16 | 19 |
| `Priority:Assign:custom-named` | PriorityClass | Assegnazione PriorityClass (Classe custom applicativa) | 16 | 14 | 5.73% | 6.43% | 5.19% | 16 | 17 |
| `Priority:Assign:custom-standard-or-low` | PriorityClass | Assegnazione PriorityClass (Classe custom standard/bassa/test) | 12 | 10 | 4.30% | 4.82% | 3.90% | 12 | 12 |
| `Priority:Assign:system-cluster-critical` | PriorityClass | Assegnazione PriorityClass (system-cluster-critical (built-in cluster)) | 3 | 3 | 1.08% | 1.20% | 0.97% | 3 | 3 |
| `Priority:Assign:templated` | PriorityClass | Assegnazione PriorityClass (Parametrizzata (template Helm)) | 3 | 0 | 1.08% | 1.20% | 0.97% | 3 | 3 |

### 2.1 `Priority:Def:PreemptLowerPriority` — Definizione PriorityClass standard (PreemptLowerPriority)

- **Frequenza:** **227** repository uniche (81.36% analizzate, 73.70% indice); di cui **187** con valori statici concreti e **40** in template/fixture/doc.
- **File / Osservazioni:** 227 file, 276 osservazioni.
- **Workload/risorse osservate:** `PriorityClass` (250)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Verificare la definizione di PriorityClass con preemption abilitata (`PreemptLowerPriority`) e l'eviction di pod meno prioritari.
  - *Topologia cluster:* Cluster saturo con due PriorityClass (`low-prio`: value=100, `high-prio`: value=10000, preemptionPolicy=PreemptLowerPriority).
  - *Trigger/Stress:* Riempire il cluster con pod `low-prio`, poi sottomettere pod con `priorityClassName: high-priority`.
  - *Comportamento atteso:* Lo scheduler seleziona vittime `low-prio` sullo stesso nodo, le termina (Preempted) e schedula i pod ad alta priorità.
  - *Metriche:* Numero di eviction/preemption, Latenza di preemption, Pod Running per classe
  - *Specifica parametrica di riferimento:*

```json
{
  "apiVersion": "scheduling.k8s.io/v1",
  "kind": "PriorityClass",
  "metadata": {
    "name": "high-priority"
  },
  "value": 10000,
  "preemptionPolicy": "PreemptLowerPriority",
  "globalDefault": false
}
```

### 2.2 `Priority:Def:NonPreempting` — Definizione PriorityClass senza preemption (Never)

- **Frequenza:** **24** repository uniche (8.60% analizzate, 7.79% indice); di cui **23** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 24 file, 36 osservazioni.
- **Workload/risorse osservate:** `PriorityClass` (34), `Pod` (1)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare PriorityClass non-preempting (`preemptionPolicy: Never`): ordinamento prioritario in coda senza eviction di pod attivi.
  - *Topologia cluster:* Cluster saturo con `low-prio` (100), `high-nonpreempt` (10000, preemptionPolicy=Never) e un workload `medium` in coda.
  - *Trigger/Stress:* Sottomettere pod `high-nonpreempt` mentre il cluster è saturo, poi liberare gradualmente risorse.
  - *Comportamento atteso:* Nessun pod `low-prio` viene terminato; i pod `high-nonpreempt` restano Pending ma vengono schedulati prima dei pod `medium` appena si libera capacità.
  - *Metriche:* 0 preemption eseguite, Ordine di scheduling al rilascio risorse
  - *Specifica parametrica di riferimento:*

```json
{
  "apiVersion": "scheduling.k8s.io/v1",
  "kind": "PriorityClass",
  "metadata": {
    "name": "high-nonpreempting"
  },
  "value": 10000,
  "preemptionPolicy": "Never",
  "globalDefault": false
}
```

### 2.3 `Priority:Assign:custom-high` — Assegnazione PriorityClass (Classe custom alta priorità)

- **Frequenza:** **18** repository uniche (6.45% analizzate, 5.84% indice); di cui **16** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 18 file, 24 osservazioni.
- **Workload/risorse osservate:** `Deployment` (6), `DaemonSet` (4), `DaemonSet/Deployment` (3), `MetalLB` (3), `StatefulSet` (2), `Vault` (1), `Elasticsearch` (1), `deployment` (1)
- **Valori `priorityClassName`:** `high-priority` (7 repo), `longhorn-critical` (6 repo), `alloy-high-priority` (1 repo), `ate-node-critical` (1 repo), `drasi-infrastructure` (1 repo), `kubevirt-cluster-critical` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.
  - *Topologia cluster:* Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).
  - *Trigger/Stress:* Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.
  - *Comportamento atteso:* Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici.
  - *Metriche:* Numero di preemption eseguite, Tempo tra creazione pod e inizio esecuzione, Ordine di dequeue
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "priorityClassName": "high-priority",
  "priorityClass_definition": {
    "value": 1000000,
    "preemptionPolicy": "PreemptLowerPriority"
  }
}
```

### 2.4 `Priority:Def:GlobalDefault` — Definizione PriorityClass globalDefault=true

- **Frequenza:** **16** repository uniche (5.73% analizzate, 5.19% indice); di cui **16** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 16 file, 19 osservazioni.
- **Workload/risorse osservate:** `PriorityClass` (19)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Verificare l'assegnazione automatica della PriorityClass marcata `globalDefault: true` ai pod senza `priorityClassName` esplicito.
  - *Topologia cluster:* Cluster con una PriorityClass `globalDefault: true` (es. value=0 o negativo) e una classe alta esplicita.
  - *Trigger/Stress:* Creare un Deployment privo del campo `spec.priorityClassName`.
  - *Comportamento atteso:* Il Priority admission controller valorizza automaticamente `priorityClassName` e `priority` del pod con quelli della classe globale.
  - *Metriche:* Valore `spec.priority` assegnato ai pod senza classe esplicita, Comportamento rispetto a classi superiori/inferiori
  - *Specifica parametrica di riferimento:*

```json
{
  "apiVersion": "scheduling.k8s.io/v1",
  "kind": "PriorityClass",
  "metadata": {
    "name": "default-priority"
  },
  "value": 100,
  "globalDefault": true,
  "preemptionPolicy": "PreemptLowerPriority"
}
```

### 2.5 `Priority:Assign:custom-named` — Assegnazione PriorityClass (Classe custom applicativa)

- **Frequenza:** **16** repository uniche (5.73% analizzate, 5.19% indice); di cui **14** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 16 file, 17 osservazioni.
- **Workload/risorse osservate:** `Deployment` (6), `DaemonSet` (2), `Job` (1), `Elasticsearch` (1), `Pod` (1), `NodeScalingWatermark` (1)
- **Valori `priorityClassName`:** `overprovisioning` (2 repo), `add-9999-priority` (1 repo), `backup-priority` (1 repo), `cockroachdb-operator` (1 repo), `csi-gce-pd-controller` (1 repo), `csi-gce-pd-node` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.
  - *Topologia cluster:* Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).
  - *Trigger/Stress:* Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.
  - *Comportamento atteso:* Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici.
  - *Metriche:* Numero di preemption eseguite, Tempo tra creazione pod e inizio esecuzione, Ordine di dequeue
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "priorityClassName": "high-priority",
  "priorityClass_definition": {
    "value": 1000000,
    "preemptionPolicy": "PreemptLowerPriority"
  }
}
```

### 2.6 `Priority:Assign:custom-standard-or-low` — Assegnazione PriorityClass (Classe custom standard/bassa/test)

- **Frequenza:** **12** repository uniche (4.30% analizzate, 3.90% indice); di cui **10** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 12 file, 12 osservazioni.
- **Workload/risorse osservate:** `Deployment` (8)
- **Valori `priorityClassName`:** `workflow-controller` (8 repo), `amd-gpu-operator-workflow-controller-pc` (2 repo), `backstage-chart-test` (1 repo), `low-priority` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.
  - *Topologia cluster:* Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).
  - *Trigger/Stress:* Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.
  - *Comportamento atteso:* Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici.
  - *Metriche:* Numero di preemption eseguite, Tempo tra creazione pod e inizio esecuzione, Ordine di dequeue
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "priorityClassName": "high-priority",
  "priorityClass_definition": {
    "value": 1000000,
    "preemptionPolicy": "PreemptLowerPriority"
  }
}
```

### 2.7 `Priority:Assign:system-cluster-critical` — Assegnazione PriorityClass (system-cluster-critical (built-in cluster))

- **Frequenza:** **3** repository uniche (1.08% analizzate, 0.97% indice); di cui **3** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 3 file, 3 osservazioni.
- **Valori `priorityClassName`:** `system-cluster-critical` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.
  - *Topologia cluster:* Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).
  - *Trigger/Stress:* Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.
  - *Comportamento atteso:* Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici.
  - *Metriche:* Numero di preemption eseguite, Tempo tra creazione pod e inizio esecuzione, Ordine di dequeue
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "priorityClassName": "system-cluster-critical",
  "priorityClass_definition": {
    "value": "built-in",
    "preemptionPolicy": "PreemptLowerPriority"
  }
}
```

### 2.8 `Priority:Assign:templated` — Assegnazione PriorityClass (Parametrizzata (template Helm))

- **Frequenza:** **3** repository uniche (1.08% analizzate, 0.97% indice); di cui **0** con valori statici concreti e **3** in template/fixture/doc.
- **File / Osservazioni:** 3 file, 3 osservazioni.
- **Workload/risorse osservate:** `Deployment` (1)
- **Valori `priorityClassName`:** `$KUBE_APP-$KUBE_DEPLOY_ID-priority` (1 repo), `{{ $priorityClassName }}` (1 repo), `{{ .Release.Name }}-workers` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare ordinamento in coda e preemption rispetto a workload di bassa priorità in cluster saturo.
  - *Topologia cluster:* Cluster a capacità limitata saturato al ~95% da pod filler `low-priority` (valore 100).
  - *Trigger/Stress:* Sottomettere i pod ad alta priorità mentre la coda contiene già pod a bassa priorità o il cluster è pieno.
  - *Comportamento atteso:* Lo scheduler seleziona e termina (evict) i pod `low-priority` necessari per liberare spazio ai pod critici.
  - *Metriche:* Numero di preemption eseguite, Tempo tra creazione pod e inizio esecuzione, Ordine di dequeue
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "priorityClassName": "high-priority",
  "priorityClass_definition": {
    "value": 1000000,
    "preemptionPolicy": "PreemptLowerPriority"
  }
}
```

## 3. Profili composti ricorrenti che coinvolgono `priority` (combinazioni multi-vincolo nello stesso file)

Questi profili catturano come i vincoli vengono **combinati insieme** su un singolo workload o manifest, elemento essenziale per generare scenari sperimentali realistici non isolati.

| Profilo | Combinazione di pattern atomici | Repo uniche | Concrete | % analizzate | % indice | File |
|---|---|---:|---:|---:|---:|---:|
| `PROFILE-01` | `Priority:Assign:custom-named` + `Priority:Def:PreemptLowerPriority` | 12 | 11 | 4.30% | 3.90% | 12 |
| `PROFILE-02` | `Priority:Assign:custom-standard-or-low` + `Priority:Def:PreemptLowerPriority` | 10 | 8 | 3.58% | 3.25% | 10 |
| `PROFILE-03` | `Priority:Def:GlobalDefault` + `Priority:Def:PreemptLowerPriority` | 9 | 9 | 3.23% | 2.92% | 9 |
| `PROFILE-04` | `PodAntiAff:Preferred:Hostname` + `Priority:Assign:custom-high` + `Priority:Def:PreemptLowerPriority` | 7 | 6 | 2.51% | 2.27% | 7 |
| `PROFILE-05` | `Priority:Assign:custom-high` + `Priority:Def:PreemptLowerPriority` | 7 | 6 | 2.51% | 2.27% | 7 |
| `PROFILE-06` | `Priority:Def:NonPreempting` + `Priority:Def:PreemptLowerPriority` | 4 | 4 | 1.43% | 1.30% | 4 |
| `PROFILE-07` | `Priority:Def:GlobalDefault` + `Priority:Def:NonPreempting` + `Priority:Def:PreemptLowerPriority` | 3 | 3 | 1.08% | 0.97% | 3 |
| `PROFILE-08` | `Priority:Assign:templated` + `Priority:Def:PreemptLowerPriority` | 2 | 1 | 0.72% | 0.65% | 2 |

### PROFILE-01: Priority:Assign:custom-named + Priority:Def:PreemptLowerPriority

- **Frequenza:** **12** repository (4.30% analizzate), 12 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-02: Priority:Assign:custom-standard-or-low + Priority:Def:PreemptLowerPriority

- **Frequenza:** **10** repository (3.58% analizzate), 10 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-03: Priority:Def:GlobalDefault + Priority:Def:PreemptLowerPriority

- **Frequenza:** **9** repository (3.23% analizzate), 9 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-04: PodAntiAff:Preferred:Hostname + Priority:Assign:custom-high + Priority:Def:PreemptLowerPriority

- **Frequenza:** **7** repository (2.51% analizzate), 7 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-05: Priority:Assign:custom-high + Priority:Def:PreemptLowerPriority

- **Frequenza:** **7** repository (2.51% analizzate), 7 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-06: Priority:Def:NonPreempting + Priority:Def:PreemptLowerPriority

- **Frequenza:** **4** repository (1.43% analizzate), 4 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-07: Priority:Def:GlobalDefault + Priority:Def:NonPreempting + Priority:Def:PreemptLowerPriority

- **Frequenza:** **3** repository (1.08% analizzate), 3 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-08: Priority:Assign:templated + Priority:Def:PreemptLowerPriority

- **Frequenza:** **2** repository (0.72% analizzate), 2 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### Archetipi macro di co-occorrenza (varianti accorpate per tipo di vincolo)

| Archetipo multi-vincolo | Repo uniche | % analizzate | File |
|---|---:|---:|---:|
| `Priority:Assign:custom-named` + `Priority:Def:PreemptLowerPriority` | 12 | 4.30% | 12 |
| `Priority:Assign:custom-standard-or-low` + `Priority:Def:PreemptLowerPriority` | 10 | 3.58% | 10 |
| `Priority:Def:GlobalDefault` + `Priority:Def:PreemptLowerPriority` | 9 | 3.23% | 9 |
| `PodAntiAff:Preferred:Hostname` + `Priority:Assign:custom-high` + `Priority:Def:PreemptLowerPriority` | 7 | 2.51% | 7 |
| `Priority:Assign:custom-high` + `Priority:Def:PreemptLowerPriority` | 7 | 2.51% | 7 |
| `Priority:Def:NonPreempting` + `Priority:Def:PreemptLowerPriority` | 4 | 1.43% | 4 |
| `Priority:Def:GlobalDefault` + `Priority:Def:NonPreempting` + `Priority:Def:PreemptLowerPriority` | 3 | 1.08% | 3 |
| `Priority:Assign:templated` + `Priority:Def:PreemptLowerPriority` | 2 | 0.72% | 2 |

## 5. Limiti dell'analisi e avvertenze sperimentali

- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.
- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata (es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.
- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.
