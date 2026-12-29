# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes

- Focus analisi: **`priority`** (PriorityClass (priorityClassName, PriorityClass))
- Modalità di generazione: **`ai`** (`gemini` / `gemini-3.6-flash`)
- Generato: 2026-12-02T17:35:00.692906+00:00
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

## 2. Catalogo Consolidato AI & Scenari Sperimentali (con frequenze verificate)

I raggruppamenti semantici e i blueprint sperimentali seguenti sono generati dall'LLM; **tutti i conteggi e le percentuali di repository sono ricalcolati deterministicamente** dall'unione degli ID sorgente referenziati.

| ID | Pattern consolidato | Tipo | Repo uniche | % analizzate | % indice | File |
|---|---|---|---:|---:|---:|---:|
| `EXP-01` | Standard Preempting PriorityClass Definition | atomic | 227 | 81.36% | 73.70% | 227 |
| `EXP-05` | Low/Named Priority Assignment for Non-Critical Workloads | composite | 22 | 7.89% | 7.14% | 22 |
| `EXP-03` | Global Default PriorityClass Configuration | atomic | 12 | 4.30% | 3.90% | 12 |
| `EXP-04` | High Priority Workload Assignment | composite | 7 | 2.51% | 2.27% | 7 |
| `EXP-07` | High Priority with Preferred Pod Anti-Affinity | composite | 7 | 2.51% | 2.27% | 7 |
| `EXP-08` | High Priority with Hard Topology and Node Constraints | composite | 5 | 1.79% | 1.62% | 5 |
| `EXP-02` | Non-Preempting PriorityClass Definition | atomic | 4 | 1.43% | 1.30% | 4 |
| `EXP-06` | System Cluster Critical Priority for Node Infra | composite | 1 | 0.36% | 0.32% | 1 |

### EXP-01: Standard Preempting PriorityClass Definition

- **Frequenza verificata:** **227** repository (81.36% analizzate, 73.70% indice), 227 file
- **ID sorgente aggregati:** `Priority:Def:PreemptLowerPriority`
- **Descrizione:** Definizione di una PriorityClass standard con valore di priorità elevato e politica di preemption di default (PreemptLowerPriority). Consente ai pod associati di scacciare pod a priorità inferiore quando le risorse del cluster sono saturate.
- **Note di realismo:** Presente in oltre l'81% dei repository analizzati come meccanismo primario per la protezione dei carichi critici.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: <high-priority-class>
value: 1000000
globalDefault: false
description: "PriorityClass standard con preemption abilitata per carichi critici."
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi worker con 4 CPU e 16GB RAM ciascuno
  - *Setup workload:* Pod a bassa priorità che occupano la capacità totale del cluster (es. 12 CPU totali), seguiti dall'invio di pod con <high-priority-class> (richiesta 4 CPU).
  - *Trigger / Stress:* Saturazione intenzionale delle risorse del cluster tramite pod di background a priorità standard/bassa.
  - *Comportamento atteso dello scheduler:* Il plugin di preemption sceglie le vittime a priorità inferiore, le cancella (eviction) e pianifica immediatamente i pod a priorità più alta.
  - *Metriche da raccogliere:* scheduler_preemption_attempts_total, scheduler_pod_scheduling_duration_seconds, pod_eviction_latency

### EXP-05: Low/Named Priority Assignment for Non-Critical Workloads

- **Frequenza verificata:** **22** repository (7.89% analizzate, 7.14% indice), 22 file
- **ID sorgente aggregati:** `Priority:Assign:custom-named, Priority:Assign:custom-standard-or-low, Priority:Def:PreemptLowerPriority, PROFILE-01, PROFILE-02`
- **Descrizione:** Assegnazione di classi di priorità esplicite custom (es. workflow controller, batch, overprovisioning) con valore basso o medio per prevenire l'impatto sui carichi principali.
- **Note di realismo:** Pattern tipico di architetture con worker di CI/CD, crawler o pod di buffer/overprovisioning.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <worker-app>
  labels:
    app: <worker-app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app: <worker-app>
  template:
    metadata:
      labels:
        app: <worker-app>
    spec:
      priorityClassName: <low-priority-class>
      containers:
      - name: worker
        image: registry.k8s.io/pause:3.9
        resources:
          requests:
            cpu: "500m"
            memory: "512Mi"
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 2 nodi worker
  - *Setup workload:* Inizio pianificazione con <worker-app> (priorità bassa). Successivo arrivo di workload con priorità normale/alta.
  - *Trigger / Stress:* Richiesta di risorse da parte di altri pod quando i nodi sono occupati dai worker a bassa priorità.
  - *Comportamento atteso dello scheduler:* I pod low-priority vengono sacrificati (preempted) immediatamente in favore dei nuovi pod con priorità superiore.
  - *Metriche da raccogliere:* scheduler_e2e_scheduling_latency_seconds, eviction_rate_by_priority

### EXP-03: Global Default PriorityClass Configuration

- **Frequenza verificata:** **12** repository (4.30% analizzate, 3.90% indice), 12 file
- **ID sorgente aggregati:** `Priority:Def:GlobalDefault, Priority:Def:PreemptLowerPriority, PROFILE-03, PROFILE-07`
- **Descrizione:** Configurazione di una PriorityClass con globalDefault=true. Tutti i pod nel cluster che non specificano esplicitamente un priorityClassName ereditano automaticamente questa priorità di default.
- **Note di realismo:** Presente nel 5.7% dei repository. Può esistere una sola PriorityClass con globalDefault=true attiva nel cluster.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: <default-app-priority>
value: 1000
globalDefault: true
description: "Priorità predefinita globale per tutti i pod sprovvisti di priorityClassName."
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi worker
  - *Setup workload:* Deployment standard senza specificare priorityClassName nel PodSpec.
  - *Trigger / Stress:* Distribuzione di pod applicativi generici su cluster in cui è definita la PriorityClass con globalDefault=true.
  - *Comportamento atteso dello scheduler:* Admmission controller assegna automaticamente il valore di priorità 1000 ai pod in ingresso.
  - *Metriche da raccogliere:* pod_priority_value_distribution, admission_webhook_latency

### EXP-04: High Priority Workload Assignment

- **Frequenza verificata:** **7** repository (2.51% analizzate, 2.27% indice), 7 file
- **ID sorgente aggregati:** `Priority:Assign:custom-high, Priority:Def:PreemptLowerPriority, PROFILE-05`
- **Descrizione:** Assegnazione esplicita di una classe ad alta priorità custom a pod di infrastruttura o database critici per garantirne il posizionamento e la resilienza a discapito di workload minori.
- **Note di realismo:** Pattern frequente per storage distribuito, ingress controller e componenti di monitoraggio.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <critical-app>
  labels:
    app: <critical-app>
spec:
  replicas: 2
  selector:
    matchLabels:
      app: <critical-app>
  template:
    metadata:
      labels:
        app: <critical-app>
    spec:
      priorityClassName: <high-priority-class>
      containers:
      - name: app
        image: registry.k8s.io/pause:3.9
        resources:
          requests:
            cpu: "1"
            memory: "1Gi"
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi worker (4 CPU ciascuno)
  - *Setup workload:* Pod applicativi standard (priorità 100) che occupano tutte le CPU, seguiti da 2 repliche di <critical-app> con priorityClassName ad alta priorità.
  - *Trigger / Stress:* Saturazione delle CPU e avvio simultaneo del Deployment critico.
  - *Comportamento atteso dello scheduler:* Lo scheduler sfrutta la fase di Preemption per terminare i pod standard necessari a fare spazio ai pod critici.
  - *Metriche da raccogliere:* scheduler_preemption_attempts_total, pod_start_slowness, evicted_pods_counter

### EXP-07: High Priority with Preferred Pod Anti-Affinity

- **Frequenza verificata:** **7** repository (2.51% analizzate, 2.27% indice), 7 file
- **ID sorgente aggregati:** `Priority:Assign:custom-high, Priority:Def:PreemptLowerPriority, PROFILE-04`
- **Descrizione:** Combinazione di alta priorità con anti-affinità preferenziale di pod (hostname). I pod ad alta priorità cercano di distribuirsi su nodi diversi, ma possono co-locarsi se le risorse sono ristrette, sacrificando prima i pod di priorità minore.
- **Note di realismo:** Rappresenta un pattern ad alta disponibilità molto diffuso (profilo con 7 repository nel dataset).
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <ha-critical-app>
  labels:
    app: <ha-critical-app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app: <ha-critical-app>
  template:
    metadata:
      labels:
        app: <ha-critical-app>
    spec:
      priorityClassName: <high-priority-class>
      affinity:
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - <ha-critical-app>
              topologyKey: kubernetes.io/hostname
      containers:
      - name: app
        image: registry.k8s.io/pause:3.9
        resources:
          requests:
            cpu: "1"
            memory: "1Gi"
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi worker (2 CPU ciascuno)
  - *Setup workload:* Nodi occupati in parte da pod normali. Avvio di 3 repliche con alta priorità e soft anti-affinity su hostname.
  - *Trigger / Stress:* Simulare il fallimento di un nodo worker costringendo il re-scheduling dei pod ad alta priorità su 2 nodi rimasti.
  - *Comportamento atteso dello scheduler:* Lo scheduler tenta prima di distribuire i pod su nodi distinti (scoring); se impossibilitato, esegue la preemption di pod non critici e accetta la co-locazione.
  - *Metriche da raccogliere:* scheduler_score_plugin_duration_seconds, pod_node_distribution_ratio, preemption_events_total

### EXP-08: High Priority with Hard Topology and Node Constraints

- **Frequenza verificata:** **5** repository (1.79% analizzate, 1.62% indice), 5 file
- **ID sorgente aggregati:** `Priority:Assign:custom-high, Priority:Assign:custom-named, Priority:Def:PreemptLowerPriority, PROFILE-09, PROFILE-11, PROFILE-16, PROFILE-19, PROFILE-20`
- **Descrizione:** Interazione complessa tra classe di priorità elevata, regole rigide di NodeAffinity (zone/labels) e vincoli rigidi di PodAntiAffinity (hostname) o Topology Spread Constraints. La preemption viene eseguita SOLTANTO sui nodi che soddisfano tutti i vincoli di filtro hard.
- **Note di realismo:** Dimostra come i vincoli rigidi di filtro limitino i candidati per la preemption, potendo causare pod Pending anche con risorse globali libere.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: <stateful-critical-app>
  labels:
    app: <stateful-critical-app>
spec:
  replicas: 2
  serviceName: <stateful-critical-app>
  selector:
    matchLabels:
      app: <stateful-critical-app>
  template:
    metadata:
      labels:
        app: <stateful-critical-app>
    spec:
      priorityClassName: <high-priority-class>
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: topology.kubernetes.io/zone
                operator: In
                values:
                - <zone-a>
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - <stateful-critical-app>
            topologyKey: kubernetes.io/hostname
      containers:
      - name: db
        image: registry.k8s.io/pause:3.9
        resources:
          requests:
            cpu: "2"
            memory: "2Gi"
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 2 zone (<zone-a>, <zone-b>), 2 nodi per zona
  - *Setup workload:* Nodi di <zone-a> completamente occupati da pod con priorità bassa. Nodi di <zone-b> liberi. Tentativo di schedulare pod in <zone-a> con hard node affinity.
  - *Trigger / Stress:* Saturare i nodi ammissibili della zona specifica prima di avviare il workload critico vincolato a quella zona.
  - *Comportamento atteso dello scheduler:* Lo scheduler limita l'analisi di preemption esclusivamente ai nodi in <zone-a> che non violano la PodAntiAffinity rigida, ignorando la disponibilità di <zone-b>.
  - *Metriche da raccogliere:* scheduler_filtering_duration_seconds, preemption_victims_per_node, unschedulable_pods_count

### EXP-02: Non-Preempting PriorityClass Definition

- **Frequenza verificata:** **4** repository (1.43% analizzate, 1.30% indice), 4 file
- **ID sorgente aggregati:** `Priority:Def:NonPreempting, PROFILE-06`
- **Descrizione:** Definizione di una PriorityClass con preemptionPolicy impostata su 'Never'. I pod associati vengono posizionati in testa alla coda di scheduling rispetto ai pod con priorità inferiore, ma non causano l'eviction di pod già in esecuzione se le risorse scarseggiano.
- **Note di realismo:** Utilizzato per batch job o workload ad alta priorità di coda che non devono interrompere servizi già attivi.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: scheduling.k8s.io/v1
kind: PriorityClass
metadata:
  name: <non-preempting-priority>
value: 500000
preemptionPolicy: Never
globalDefault: false
description: "Priorità elevata nella coda di scheduling senza eviction dei pod esistenti."
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 2 nodi worker con capacità limitata (2 CPU ciascuno)
  - *Setup workload:* Cluster completamente saturo di pod con priorità 100. Inserimento di pod con <non-preempting-priority> (valore 500000).
  - *Trigger / Stress:* Mancanza di risorse disponibili nel cluster al momento dell'arrivo del pod senza preemption.
  - *Comportamento atteso dello scheduler:* I pod rimangono in stato Pending finché non si liberano risorse spontaneamente; non viene generata alcuna eviction su pod esistenti.
  - *Metriche da raccogliere:* scheduler_pending_pods, scheduler_unschedulable_pods, scheduler_preemption_victims

### EXP-06: System Cluster Critical Priority for Node Infra

- **Frequenza verificata:** **1** repository (0.36% analizzate, 0.32% indice), 1 file
- **ID sorgente aggregati:** `Priority:Assign:system-cluster-critical, Priority:Def:PreemptLowerPriority, PROFILE-10`
- **Descrizione:** Uso della PriorityClass built-in 'system-cluster-critical' abbinata a vincoli di affinità di nodo (control-plane/role) per garantire l'esecuzione incondizionata dei componenti di sistema.
- **Note di realismo:** Riservato a componenti core di rete, CNI, storage driver o agenti di cluster essenziali.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: <system-agent>
  namespace: kube-system
  labels:
    app: <system-agent>
spec:
  selector:
    matchLabels:
      app: <system-agent>
  template:
    metadata:
      labels:
        app: <system-agent>
    spec:
      priorityClassName: system-cluster-critical
      nodeSelector:
        node-role.kubernetes.io/control-plane: ""
      tolerations:
      - key: node-role.kubernetes.io/control-plane
        operator: Exists
        effect: NoSchedule
      containers:
      - name: agent
        image: registry.k8s.io/pause:3.9
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi di control-plane con taint e nodi worker ordinari
  - *Setup workload:* DaemonSet di sistema posizionato su nodi control-plane.
  - *Trigger / Stress:* Pressione elevata di memoria/CPU sui nodi di control plane generata da altri pod di sistema.
  - *Comportamento atteso dello scheduler:* Il pod system-cluster-critical mantiene la massima priorità assoluta e non viene mai preemption-evicted da pod utente.
  - *Metriche da raccogliere:* pod_status_phase, system_pod_availability_pct

### Suite sperimentale minima consigliata (AI)

1. **Preemption Efficiency & Eviction Latency Test** (`EXP-01, EXP-04, EXP-05`)
   - *Obiettivo:* Misurare il tempo necessario a kube-scheduler per individuare le vittime, inviare l'eviction ed effettuare il binding di un pod ad alta priorità in presenza di cluster totalmente saturo da pod a bassa priorità.
   - *Sweep parametri:* Numero pod di sfondo 50..200, Repliche High-Priority 1..10, Nodi 4
2. **Non-Preempting Priority Queue Behavior** (`EXP-02, EXP-03`)
   - *Obiettivo:* Verificare il corretto ordinamento della coda di scheduling (PrioritySort) in assenza di eviction quando le risorse si liberano gradualmente.
   - *Sweep parametri:* Frequenza di rilascio risorse 1 pod/sec, Rapporto pod non-preempting vs normali 3:1
3. **Preemption Under Multi-Constraint Strain (Zone & Anti-Affinity)** (`EXP-07, EXP-08`)
   - *Obiettivo:* Valutare l'overhead dell'algoritmo di preemption quando deve calcolare quali pod terminare senza violare vincoli rigidi di NodeAffinity e PodAntiAffinity.
   - *Sweep parametri:* Nodi per zona 2..6, Numero zone 3, Repliche High Priority 4..12, Pod sanzionabili per nodo 5..15
4. **System Infrastructure Shielding Test** (`EXP-06`)
   - *Obiettivo:* Dimostrare che i workload critici di sistema (system-cluster-critical) non subiscono mai starvation o eviction anche durante picchi estremi di carico applicativo.
   - *Sweep parametri:* Carico CPU synthetic 100% su nodi control plane, Repliche DaemonSet di sistema 3

### Insight sulle combinazioni multi-vincolo (AI)

- La preemption è strettamente subordinata alla fase di Filter: se un nodo viene scartato per NodeAffinity o PodAntiAffinity rigida, lo scheduler non considera i pod su quel nodo come candidati alla preemption, anche se a priorità inferiore.
- L'uso combinato di PriorityClass ad alta priorità e PodAntiAffinity preferenziale (scoring) permette di bilanciare disponibilità e resilienza: il pod viene posizionato su un nodo libero se disponibile, altrimenti forza l'eviction su un nodo occupato pur di essere schedulato.
- L'assenza di preemption (preemptionPolicy: Never) trasforma il concetto di PriorityClass in una sola prioritizzazione di coda (scheduling queue sorting), annullando l'impatto distruttivo su workload batch in corso.

## 3. Pattern atomici ricorrenti — focus `priority` (soglia >= 2 repository)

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

### 3.1 `Priority:Def:PreemptLowerPriority` — Definizione PriorityClass standard (PreemptLowerPriority)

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

### 3.2 `Priority:Def:NonPreempting` — Definizione PriorityClass senza preemption (Never)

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

### 3.3 `Priority:Assign:custom-high` — Assegnazione PriorityClass (Classe custom alta priorità)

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

### 3.4 `Priority:Def:GlobalDefault` — Definizione PriorityClass globalDefault=true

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

### 3.5 `Priority:Assign:custom-named` — Assegnazione PriorityClass (Classe custom applicativa)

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

### 3.6 `Priority:Assign:custom-standard-or-low` — Assegnazione PriorityClass (Classe custom standard/bassa/test)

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

### 3.7 `Priority:Assign:system-cluster-critical` — Assegnazione PriorityClass (system-cluster-critical (built-in cluster))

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

### 3.8 `Priority:Assign:templated` — Assegnazione PriorityClass (Parametrizzata (template Helm))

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

## 4. Profili composti ricorrenti che coinvolgono `priority` (combinazioni multi-vincolo nello stesso file)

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

## 6. Limiti dell'analisi e avvertenze sperimentali

- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.
- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata (es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.
- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.
