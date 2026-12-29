# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes

- Focus analisi: **`topology`** (Topology Spread Constraints (topologySpreadConstraints))
- Modalità di generazione: **`ai`** (`gemini` / `gemini-3.5-flash-lite`)
- Generato: 2026-12-02T16:17:42.444735+00:00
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

## 2. Catalogo Consolidato AI & Scenari Sperimentali (con frequenze verificate)

I raggruppamenti semantici e i blueprint sperimentali seguenti sono generati dall'LLM; **tutti i conteggi e le percentuali di repository sono ricalcolati deterministicamente** dall'unione degli ID sorgente referenziati.

| ID | Pattern consolidato | Tipo | Repo uniche | % analizzate | % indice | File |
|---|---|---|---:|---:|---:|---:|
| `EXP-01` | TopologySpread Hard su Hostname con maxSkew=1 | atomic | 173 | 39.77% | 30.19% | 173 |
| `EXP-02` | TopologySpread Hard su Zona con maxSkew=1 | atomic | 83 | 19.08% | 14.49% | 83 |
| `EXP-03` | TopologySpread Soft su Zona con maxSkew=1 | atomic | 19 | 4.37% | 3.32% | 19 |
| `EXP-04` | TopologySpread Soft su Hostname con maxSkew=1 | atomic | 12 | 2.76% | 2.09% | 12 |
| `EXP-06` | Composto: Priority System Critical + TopologySpread Hostname | composite | 11 | 2.53% | 1.92% | 11 |
| `EXP-05` | TopologySpread Hard su Hostname con maxSkew maggiore di 1 | atomic | 7 | 1.61% | 1.22% | 7 |
| `EXP-07` | Composto: NodeAffinity + PodAntiAffinity + TSC Zone | composite | 6 | 1.38% | 1.05% | 6 |
| `EXP-08` | Composto: TSC Hard su Zone + TSC Soft su Hostname | composite | 6 | 1.38% | 1.05% | 6 |

### EXP-01: TopologySpread Hard su Hostname con maxSkew=1

- **Frequenza verificata:** **173** repository (39.77% analizzate, 30.19% indice), 173 file
- **ID sorgente aggregati:** `TSC:Hard:Hostname:maxSkew=1`
- **Descrizione:** Vincolo di topology spread rigido basato sulla chiave kubernetes.io/hostname con whenUnsatisfiable: DoNotSchedule e maxSkew: 1. È il pattern più diffuso nei manifest reali per imporre il bilanciamento dei pod su singoli nodi.
- **Note di realismo:** Rappresenta oltre il 39% delle osservazioni totali nei repository analizzati.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con almeno 3 nodi etichettati con kubernetes.io/hostname
  - *Setup workload:* Deployment con 3 o più repliche
  - *Trigger / Stress:* Schedulazione sequenziale delle repliche per verificare il rifiuto sullo stesso nodo
  - *Comportamento atteso dello scheduler:* Il kube-scheduler rifiuta di posizionare più di 1 pod sullo stesso nodo (DoNotSchedule)
  - *Metriche da raccogliere:* scheduler_pending_pods, scheduler_scheduling_duration_seconds

### EXP-02: TopologySpread Hard su Zona con maxSkew=1

- **Frequenza verificata:** **83** repository (19.08% analizzate, 14.49% indice), 83 file
- **ID sorgente aggregati:** `TSC:Hard:Zone:maxSkew=1`
- **Descrizione:** Vincolo di topology spread rigido basato sulla chiave topology.kubernetes.io/zone con whenUnsatisfiable: DoNotSchedule e maxSkew: 1, usato per garantire alta disponibilità multi-zona.
- **Note di realismo:** Presente in circa il 19% dei repository, fondamentale per testare resilienza infrastrutturale.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster distribuito su almeno 3 zone (topology.kubernetes.io/zone)
  - *Setup workload:* Deployment con numero di repliche multiplo o pari alle zone disponibili
  - *Trigger / Stress:* Simulazione di outage di una zona per osservare il blocco o la ridistribuzione
  - *Comportamento atteso dello scheduler:* I pod vengono distribuiti equamente tra le zone attive; in caso di squilibrio oltre la skew, i nuovi pod restano Pending
  - *Metriche da raccogliere:* scheduler_pending_pods, node_zone_pod_distribution

### EXP-03: TopologySpread Soft su Zona con maxSkew=1

- **Frequenza verificata:** **19** repository (4.37% analizzate, 3.32% indice), 19 file
- **ID sorgente aggregati:** `TSC:Soft:Zone:maxSkew=1`
- **Descrizione:** Vincolo di topology spread flessibile basato su topology.kubernetes.io/zone con whenUnsatisfiable: ScheduleAnyway e maxSkew: 1, per tentare il bilanciamento ma permettere la schedulazione in caso di carenza di domini.
- **Note di realismo:** Pattern soft utile per carichi che privilegiano la disponibilità immediata rispetto al perfetto bilanciamento.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 5
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster multi-zona con capacità sbilanciata tra le zone
  - *Setup workload:* Deployment con un numero elevato di repliche rispetto alle zone
  - *Trigger / Stress:* Saturation test di una singola zona per verificare l'fallback ScheduleAnyway
  - *Comportamento atteso dello scheduler:* Il scheduler assegna punteggi di favore per il bilanciamento ma non blocca la schedulazione se la skew è violata
  - *Metriche da raccogliere:* scheduler_scheduling_attempts_total, pod_zone_spread_deviation

### EXP-04: TopologySpread Soft su Hostname con maxSkew=1

- **Frequenza verificata:** **12** repository (2.76% analizzate, 2.09% indice), 12 file
- **ID sorgente aggregati:** `TSC:Soft:Hostname:maxSkew=1`
- **Descrizione:** Vincolo di topology spread flessibile basato su kubernetes.io/hostname con whenUnsatisfiable: ScheduleAnyway e maxSkew: 1.
- **Note di realismo:** Osservato in contesti di storage distribuito e carichi resilienti.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: <app>
spec:
  replicas: 4
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con un numero di nodi inferiore alle repliche del workload
  - *Setup workload:* StatefulSet o Deployment con repliche > numero di nodi
  - *Trigger / Stress:* Esaurimento dei nodi disponibili per forzare la co-locazione
  - *Comportamento atteso dello scheduler:* I pod vengono co-locati sullo stesso nodo nonostante il vincolo, penalizzando lo score ma evitando lo stallo
  - *Metriche da raccogliere:* scheduler_pending_pods

### EXP-06: Composto: Priority System Critical + TopologySpread Hostname

- **Frequenza verificata:** **11** repository (2.53% analizzate, 1.92% indice), 11 file
- **ID sorgente aggregati:** `TSC:Hard:Hostname:maxSkew=1, PROFILE-01`
- **Descrizione:** Profilo composto in cui un carico con priorità di sistema critica (PriorityClass system-cluster-critical) applica contemporaneamente un vincolo TSC rigido su hostname.
- **Note di realismo:** Profilo molto ricorrente per componenti di infrastruttura critica (es. CNI, storage drivers).
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      priorityClassName: system-cluster-critical
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster saturo con nodi limitati
  - *Setup workload:* Deployment critico con priorityClassName elevata e TSC rigido
  - *Trigger / Stress:* Preemptor test: inserimento del carico critico in un cluster pieno per osservare la preemption combinata con il vincolo di topology
  - *Comportamento atteso dello scheduler:* Il scheduler esegue la preemption dei pod a bassa priorità rispettando ove possibile il vincolo di topology spread
  - *Metriche da raccogliere:* scheduler_preemption_victims_total, scheduler_pending_pods

### EXP-05: TopologySpread Hard su Hostname con maxSkew maggiore di 1

- **Frequenza verificata:** **7** repository (1.61% analizzate, 1.22% indice), 7 file
- **ID sorgente aggregati:** `TSC:Hard:Hostname:maxSkew=>1`
- **Descrizione:** Vincolo rigido su hostname con tolleranza di sbilanciamento (maxSkew > 1, es. 2 o 3).
- **Note di realismo:** Utile quando si accetta una leggera asimmetria per evitare colli di bottiglia di schedulazione.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 5
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 2
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con un numero ridotto di nodi
  - *Setup workload:* Deployment con repliche moderate
  - *Trigger / Stress:* Misurazione della tolleranza di densità dei pod per nodo
  - *Comportamento atteso dello scheduler:* Consente una differenza massima di maxSkew repliche tra i nodi prima di bloccare ulteriori piazzamenti
  - *Metriche da raccogliere:* pod_per_node_ratio

### EXP-07: Composto: NodeAffinity + PodAntiAffinity + TSC Zone

- **Frequenza verificata:** **6** repository (1.38% analizzate, 1.05% indice), 6 file
- **ID sorgente aggregati:** `TSC:Hard:Zone:maxSkew=1, PROFILE-02`
- **Descrizione:** Combinazione avanzata di NodeAffinity (per selezionare istanze specifiche), PodAntiAffinity su hostname (per isolare i pod sullo stesso nodo) e TopologySpreadConstraints su zona.
- **Note di realismo:** Evidenzia la complessa interazione tra i plugin di scheduling tradizionali e il framework armonizzato di Topology Spread.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: node.kubernetes.io/instance-type
                operator: In
                values:
                - <pool-x>
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            - labelSelector:
                matchLabels:
                  app.kubernetes.io/name: <app>
              topologyKey: kubernetes.io/hostname
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster multi-zona con nodi di tipo specifico (<pool-x>)
  - *Setup workload:* Deployment con triplice vincolo (NodeAffinity + AntiAffinity + TSC)
  - *Trigger / Stress:* Validazione del filtraggio combinato in fase di scheduling
  - *Comportamento atteso dello scheduler:* Il filtro scarta i nodi non idonei per affinity, poi applica l'anti-affinity e infine valuta il bilanciamento di zona tramite TSC
  - *Metriche da raccogliere:* scheduler_filter_duration_seconds, scheduler_plugin_execution_duration_seconds

### EXP-08: Composto: TSC Hard su Zone + TSC Soft su Hostname

- **Frequenza verificata:** **6** repository (1.38% analizzate, 1.05% indice), 6 file
- **ID sorgente aggregati:** `TSC:Hard:Zone:maxSkew=1, TSC:Soft:Hostname:maxSkew=1, PROFILE-04`
- **Descrizione:** Profilo composto utilizzato tipicamente da operatori di storage distribuito (es. Ceph) che richiedono rigidità sul livello di zona ma flessibilità sul livello di nodo.
- **Note di realismo:** Pattern frequente in database distribuiti e sistemi storage cloud-native.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app.kubernetes.io/name: <app>
  template:
    metadata:
      labels:
        app.kubernetes.io/name: <app>
    spec:
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      - maxSkew: 1
        topologyKey: kubernetes.io/hostname
        whenUnsatisfiable: ScheduleAnyway
        labelSelector:
          matchLabels:
            app.kubernetes.io/name: <app>
      containers:
      - name: main
        image: registry.k8s.io/pause:3.8
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster multi-zona con numero limitato di nodi per zona
  - *Setup workload:* StatefulSet con 3 repliche
  - *Trigger / Stress:* Verifica del comportamento quando i nodi in una zona sono inferiori alle repliche
  - *Comportamento atteso dello scheduler:* Il vincolo duro di zona blocca lo sbilanciamento inter-zona, mentre il vincolo soft su hostname permette la co-locazione se necessario
  - *Metriche da raccogliere:* scheduler_pending_pods, storage_replica_distribution

### Suite sperimentale minima consigliata (AI)

1. **suite-tsc-hostname-skew** (`EXP-01, EXP-05`)
   - *Obiettivo:* Misurare l'impatto di diverse soglie di maxSkew su hostnames in termini di latenza di scheduling e densità dei pod.
   - *Sweep parametri:* repliche: [3, 6, 9], maxSkew: [1, 2], nodi: 3
2. **suite-tsc-zone-resilience** (`EXP-02, EXP-03`)
   - *Obiettivo:* Confrontare il comportamento di DoNotSchedule vs ScheduleAnyway in scenari di fallimento di una zona del cluster.
   - *Sweep parametri:* zone attive: [3, 2], whenUnsatisfiable: [DoNotSchedule, ScheduleAnyway], repliche: 6
3. **suite-composite-affinity-tsc** (`EXP-06, EXP-07, EXP-08`)
   - *Obiettivo:* Valutare la penalità di calcolo e i conflitti di preemption quando coesistono NodeAffinity, Anti-Affinity e TopologySpreadConstraints.
   - *Sweep parametri:* carico concorrente: [bassa, alta saturazione], priorità workload: [standard, system-cluster-critical]

### Insight sulle combinazioni multi-vincolo (AI)

- La combinazione di PodAntiAffinity (hostname) e TopologySpreadConstraints (zone) è molto frequente nei carichi stateful per evitare colli di bottiglia fisici pur garantendo la resilienza geografica.
- L'uso congiunto di PriorityClass elevate e vincoli TSC rigidi richiede attenzione: se il cluster è saturo, il meccanismo di preemption deve interagire correttamente con il calcolo della skew per evitare cicli di scheduling continui.

## 3. Pattern atomici ricorrenti — focus `topology` (soglia >= 2 repository)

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

### 3.1 `TSC:Hard:Hostname:maxSkew=1` — TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=1)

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

### 3.2 `TSC:Hard:Zone:maxSkew=1` — TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=1)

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

### 3.3 `TSC:Soft:Zone:maxSkew=1` — TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=1)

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

### 3.4 `TSC:Soft:Hostname:maxSkew=1` — TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=1)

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

### 3.5 `TSC:Hard:Hostname:maxSkew=>1` — TopologySpread DoNotSchedule su Nodo (kubernetes.io/hostname) (maxSkew=>1)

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

### 3.6 `TSC:Hard:OtherKey:maxSkew=1` — TopologySpread DoNotSchedule su Segnaposto (color) (maxSkew=1)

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

### 3.7 `TSC:Hard:Templated` — TopologySpread Hard con parametri templated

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

### 3.8 `TSC:Hard:NodePoolOrCapacity:maxSkew=1` — TopologySpread DoNotSchedule su NodePool/Capacità (karpenter.sh/capacity-type) (maxSkew=1)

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

### 3.9 `TSC:Hard:Region:maxSkew=1` — TopologySpread DoNotSchedule su Regione (topology.kubernetes.io/region) (maxSkew=1)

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

### 3.10 `TSC:Hard:Zone:maxSkew=>1` — TopologySpread DoNotSchedule su Zona (topology.kubernetes.io/zone) (maxSkew=>1)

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

### 3.11 `TSC:Soft:Hostname:maxSkew=>1` — TopologySpread ScheduleAnyway su Nodo (kubernetes.io/hostname) (maxSkew=>1)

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

### 3.12 `TSC:Soft:Zone:maxSkew=>1` — TopologySpread ScheduleAnyway su Zona (topology.kubernetes.io/zone) (maxSkew=>1)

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

## 4. Profili composti ricorrenti che coinvolgono `topology` (combinazioni multi-vincolo nello stesso file)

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

## 5. Pattern rari (< 2 repository) o non generalizzabili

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

## 6. Limiti dell'analisi e avvertenze sperimentali

- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.
- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata (es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.
- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.
