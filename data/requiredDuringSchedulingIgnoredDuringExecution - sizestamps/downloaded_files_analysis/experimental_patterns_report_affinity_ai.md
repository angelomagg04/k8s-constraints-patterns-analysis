# Report dei Pattern Ricorrenti e Scenari Sperimentali Kubernetes

- Focus analisi: **`affinity`** (Affinity (nodeAffinity, podAffinity, podAntiAffinity))
- Modalità di generazione: **`ai`** (`gemini` / `gemini-3.6-flash`)
- Generato: 2026-12-02T17:47:03.178194+00:00
- Cartella analisi: `C:\Users\super\OneDrive\Desktop\Kubernetes\benchmining\data\requiredDuringSchedulingIgnoredDuringExecution - sizestamps\downloaded_files_analysis`

## 1. Copertura e qualità del dataset

- Repository nell'indice download: **1816**
- Repository con almeno un file analizzato con successo: **1398** (76.98% dell'indice)
- Repository con osservazioni pertinenti al focus `affinity`: **1225** (87.63% delle analizzate)
- Repository con almeno un pattern di scheduling generalizzabile (`affinity`): **1214** (86.84% delle analizzate)
- File analizzati: **1398** (con osservazioni totali: **1248**, pertinenti a `affinity`: **1225**, con pattern generalizzabili: **1214**)
- Osservazioni estratte nel focus: **1551** su **1915** totali nel dataset (correzioni automatiche di family da parametri espliciti: **0**)
- File con errori di analisi registrati: **0**

> **Nota metodologica sulle frequenze:** ogni repository viene contata **al massimo una volta** per ciascun pattern atomico o profilo composto, indipendentemente dal numero di file o repliche nella stessa repository. Le percentuali principali usano come denominatore le repository analizzate con successo.

### Tipologia delle evidenze osservate

| Origine / Natura dell'evidenza | Repository uniche | Osservazioni |
|---|---:|---:|
| Configurazione statica concreta (non template/fixture) | 957 | 1203 |
| File/valori Helm o HelmRelease | 490 | 660 |
| Contiene template non risolti (`{{ ... }}` / `$VAR`) | 107 | 135 |
| Esempio di documentazione o fixture/test (es. `antarctica-east1`) | 177 | 226 |
| Schema CRD (`openAPIV3Schema`) | 1 | 1 |

## 2. Catalogo Consolidato AI & Scenari Sperimentali (con frequenze verificate)

I raggruppamenti semantici e i blueprint sperimentali seguenti sono generati dall'LLM; **tutti i conteggi e le percentuali di repository sono ricalcolati deterministicamente** dall'unione degli ID sorgente referenziati.

| ID | Pattern consolidato | Tipo | Repo uniche | % analizzate | % indice | File |
|---|---|---|---:|---:|---:|---:|
| `EXP-01` | Pod Anti-Affinity Hard (Required) su Hostname | atomic | 356 | 25.46% | 19.60% | 356 |
| `EXP-04` | Node Affinity Hard su Label Custom e Ruoli Nodo | atomic | 341 | 24.39% | 18.78% | 341 |
| `EXP-03` | Node Affinity Hard su Architettura o Sistema Operativo | atomic | 201 | 14.38% | 11.07% | 201 |
| `EXP-07` | Pod Affinity Hard per Co-locazione (Hostname o Zona) | atomic | 93 | 6.65% | 5.12% | 93 |
| `EXP-06` | Node Affinity Hard su NodePool o Tipo Istanza Cloud | atomic | 70 | 5.01% | 3.85% | 70 |
| `EXP-02` | Pod Anti-Affinity Soft (Preferred) su Hostname | atomic | 68 | 4.86% | 3.74% | 68 |
| `EXP-08` | Node Affinity e Pod Anti-Affinity Multi-Zona Geografica | atomic | 67 | 4.79% | 3.69% | 67 |
| `EXP-05` | Node Affinity Hard per Hardware Specializzato / GPU / Storage | atomic | 59 | 4.22% | 3.25% | 59 |
| `EXP-09` | Pod Anti-Affinity Gerarchica Combinata (Hard Hostname + Soft Zone) | composite | 23 | 1.65% | 1.27% | 23 |
| `EXP-11` | Node Affinity Hard con PriorityClass Critica di Sistema | composite | 19 | 1.36% | 1.05% | 19 |
| `EXP-10` | Node Affinity Hard Arch/OS abbinata a Pod Anti-Affinity Soft | composite | 12 | 0.86% | 0.66% | 12 |
| `EXP-12` | Pod Anti-Affinity Hard con TopologySpreadConstraints | composite | 9 | 0.64% | 0.50% | 9 |

### EXP-01: Pod Anti-Affinity Hard (Required) su Hostname

- **Frequenza verificata:** **356** repository (25.46% analizzate, 19.60% indice), 356 file
- **ID sorgente aggregati:** `PodAntiAff:Required:Hostname`
- **Descrizione:** Garantisce l'isolamento completo dei Pod impedendo a due repliche dello stesso servizio di essere schedulate sullo stesso nodo fisico o virtuale. Usato comunemente nei deployment ad alta disponibilità per prevenire Single Point of Failure (SPOF) in caso di guasto dell'host.
- **Note di realismo:** Presente nel 25.46% dei repository analizzati. Rappresenta il pattern di isolamento più diffuso nei manifest statici e nei chart Helm.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-ha-deployment
  labels:
    app: <app>
spec:
  replicas: 3
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - <app>
            topologyKey: kubernetes.io/hostname
      containers:
      - name: app-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con N nodi omogenei (es. 3 nodi in una singola zona).
  - *Setup workload:* Deployment con repliche R > N per testare la saturazione del vincolo di schedulazione.
  - *Trigger / Stress:* Scalare le repliche oltre il numero di nodi disponibili nel cluster.
  - *Comportamento atteso dello scheduler:* Le prime N repliche vengono assegnate a nodi distinti nella fase Filter. Le repliche in eccesso (R - N) rimangono nello stato Pending con motivo di unschedulable 'node(s) had anti-affinity rules constraint mismatch'.
  - *Metriche da raccogliere:* scheduler_pending_pods_count, scheduling_algorithm_duration_seconds, pod_scheduled_execution_latency

### EXP-04: Node Affinity Hard su Label Custom e Ruoli Nodo

- **Frequenza verificata:** **341** repository (24.39% analizzate, 18.78% indice), 341 file
- **ID sorgente aggregati:** `NodeAff:Required:CustomLabel, NodeAff:Required:ControlPlaneOrRole`
- **Descrizione:** Vincola lo scheduling dei Pod su nodi marcati con etichette personalizzate o ruoli specifici del cluster (es. worker dedicati o control-plane per daemon di sistema).
- **Note di realismo:** Tipico per agenti di monitoraggio, storage controller o componenti CNI dedicati ai nodi di controllo o pool specializzati.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: DaemonSet
metadata:
  name: <app>-node-role-affinity
spec:
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: node-role.kubernetes.io/control-plane
                operator: Exists
      containers:
      - name: agent-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con 3 nodi worker standard e 2 nodi control-plane.
  - *Setup workload:* DaemonSet applicato al cluster con matchExpressions operator Exists su node-role.kubernetes.io/control-plane.
  - *Trigger / Stress:* Aggiunta o rimozione di nodi worker o control-plane.
  - *Comportamento atteso dello scheduler:* Il DaemonSet assegna Pod solo ed esclusivamente ai 2 nodi control-plane. I nodi worker vengono scartati durante i filtri iniziali dello scheduler.
  - *Metriche da raccogliere:* scheduler_e2e_scheduling_duration_seconds, active_pods_per_node_role

### EXP-03: Node Affinity Hard su Architettura o Sistema Operativo

- **Frequenza verificata:** **201** repository (14.38% analizzate, 11.07% indice), 201 file
- **ID sorgente aggregati:** `NodeAff:Required:ArchOrOS`
- **Descrizione:** Forza lo scheduling del Pod esclusivamente su nodi appartenenti a specifiche architetture CPU (es. amd64, arm64) o sistemi operativi (es. linux, windows), filtrando i nodi non compatibili durante la fase Filter.
- **Note di realismo:** Molto comune in infrastrutture multi-architettura (presente nel 14.38% dei repository).
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-arch-affinity
spec:
  replicas: 2
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: kubernetes.io/arch
                operator: In
                values:
                - amd64
              - key: kubernetes.io/os
                operator: In
                values:
                - linux
      containers:
      - name: app-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster eterogeneo composto da 2 nodi linux/amd64 e 2 nodi linux/arm64.
  - *Setup workload:* Deployment con vincolo required kubernetes.io/arch=amd64.
  - *Trigger / Stress:* Saturazione di memoria o CPU sui nodi amd64.
  - *Comportamento atteso dello scheduler:* Lo scheduler esclude i nodi arm64 nella fase Filter. Se i nodi amd64 non hanno risorse sufficienti, i Pod rimangono in Pending senza fallback sui nodi arm64.
  - *Metriche da raccogliere:* scheduler_plugin_execution_duration_seconds{plugin='NodeAffinity'}, pod_scheduling_attempts_total

### EXP-07: Pod Affinity Hard per Co-locazione (Hostname o Zona)

- **Frequenza verificata:** **93** repository (6.65% analizzate, 5.12% indice), 93 file
- **ID sorgente aggregati:** `PodAff:Required:Hostname, PodAff:Required:Zone`
- **Descrizione:** Forza lo scheduling del Pod target nello stesso dominio di topologia (stesso host o stessa zona) in cui è attivo un Pod di servizio correlato (es. cache locale o microservizio accoppiato).
- **Note di realismo:** Utilizzato per ridurre la latenza di rete inter-processo posizionando client e server vicini.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-frontend-colocated
spec:
  replicas: 2
  selector:
    matchLabels:
      app: <app>-frontend
  template:
    metadata:
      labels:
        app: <app>-frontend
    spec:
      affinity:
        podAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - <app>-backend
            topologyKey: kubernetes.io/hostname
      containers:
      - name: frontend-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster di 4 nodi distribuiti su 2 zone.
  - *Setup workload:* Deployment backend con 2 repliche su 2 nodi differenti; Deployment frontend con 2 repliche e PodAffinity hard verso il backend su topologyKey kubernetes.io/hostname.
  - *Trigger / Stress:* Eliminazione o reschedule di una replica del backend.
  - *Comportamento atteso dello scheduler:* Lo scheduler forza il posizionamento del Pod frontend esattamente sugli stessi nodi che ospitano i Pod backend. Se nessun backend è presente in un nodo, il frontend rifiuta la schedulazione su quel nodo.
  - *Metriche da raccogliere:* inter_pod_network_latency_seconds, scheduler_filter_filtering_duration_seconds

### EXP-06: Node Affinity Hard su NodePool o Tipo Istanza Cloud

- **Frequenza verificata:** **70** repository (5.01% analizzate, 3.85% indice), 70 file
- **ID sorgente aggregati:** `NodeAff:Required:NodePoolOrInstance`
- **Descrizione:** Instrada lo scheduling verso specifici pool di nodi gestiti da cloud provider o autoscaler (es. Karpenter, EKS NodeGroup, GKE NodePool), isolando carichi batch o spot.
- **Note di realismo:** Frequente nei manifest di produzione basati su infrastruttura cloud dinamica.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-nodepool-affinity
spec:
  replicas: 3
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: karpenter.sh/nodepool
                operator: In
                values:
                - <pool-x>
      containers:
      - name: workload-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster gestito con 2 NodePool distinti (<pool-x> e <pool-y>).
  - *Setup workload:* Deployment con 3 repliche target dirette esclusivamente a <pool-x>.
  - *Trigger / Stress:* Crescita del carico e attivazione dell'autoscaler sul solo pool interessato.
  - *Comportamento atteso dello scheduler:* Lo scheduler accoda i Pod in Pending finché l'autoscaler non alloca nuovi nodi con la label karpenter.sh/nodepool=<pool-x>.
  - *Metriche da raccogliere:* cluster_autoscaler_scale_up_latency_seconds, scheduler_pod_scheduling_attempts

### EXP-02: Pod Anti-Affinity Soft (Preferred) su Hostname

- **Frequenza verificata:** **68** repository (4.86% analizzate, 3.74% indice), 68 file
- **ID sorgente aggregati:** `PodAntiAff:Preferred:Hostname`
- **Descrizione:** Tenta di distribuire le repliche dei Pod su nodi distinti attribuendo uno score penalizzante ai nodi che ospitano già Pod simili, senza però bloccare lo scheduling nel caso in cui i nodi siano insufficienti.
- **Note di realismo:** Usato quando si desidera bilanciare il carico senza rischiare Pod in Pending a causa di vincoli troppo stringenti.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-soft-anti-affinity
  labels:
    app: <app>
spec:
  replicas: 5
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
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
                  - <app>
              topologyKey: kubernetes.io/hostname
      containers:
      - name: app-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster di 3 nodi con risorse sufficienti per ospitare tutti i Pod.
  - *Setup workload:* Deployment di 6 repliche con vincolo preferred weight=100.
  - *Trigger / Stress:* Avvio contemporaneo di più Pod rispetto ai nodi disponibili.
  - *Comportamento atteso dello scheduler:* Nella fase Score, lo scheduler favorisce l'assegnazione di 1 Pod per nodo (score massimo). Superato il limite di 1 Pod per host, colloca i restanti Pod sui nodi esistenti anziché lasciarli in Pending.
  - *Metriche da raccogliere:* scheduler_framework_extension_point_duration_seconds{plugin='NodeResourcesBalancedAllocation'}, pod_distribution_per_node

### EXP-08: Node Affinity e Pod Anti-Affinity Multi-Zona Geografica

- **Frequenza verificata:** **67** repository (4.79% analizzate, 3.69% indice), 67 file
- **ID sorgente aggregati:** `NodeAff:Required:ZoneOrRegion, PodAntiAff:Preferred:Zone`
- **Descrizione:** Combina il vincolo di appartenenza a specifiche zone di disponibilità cloud con una preferenza soft per bilanciare i Pod tra zone diverse.
- **Note di realismo:** Pattern fondamentale nei sistemi mission-critical distribuiti su infrastruttura multi-AZ.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-multi-zone
spec:
  replicas: 4
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: topology.kubernetes.io/zone
                operator: In
                values:
                - <zone-a>
                - <zone-b>
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - <app>
              topologyKey: topology.kubernetes.io/zone
      containers:
      - name: app-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster multi-zona avente 2 nodi in <zone-a>, 2 nodi in <zone-b> e 2 nodi in <zone-c>.
  - *Setup workload:* Deployment di 4 repliche con NodeAffinity hard su <zone-a>/<zone-b> e PodAntiAffinity preferred su zona.
  - *Trigger / Stress:* Guasto o cordoning di tutti i nodi appartenenti a <zone-a>.
  - *Comportamento atteso dello scheduler:* Lo scheduler esclude i nodi della <zone-c> (Filter NodeAffinity). Schedula 2 Pod in <zone-a> e 2 in <zone-b> (Score PodAntiAffinity). In caso di guasto di <zone-a>, redistribuisce i Pod rimasti esclusivamente sui nodi di <zone-b>.
  - *Metriche da raccogliere:* pod_zone_distribution_ratio, scheduling_failover_recovery_time_seconds

### EXP-05: Node Affinity Hard per Hardware Specializzato / GPU / Storage

- **Frequenza verificata:** **59** repository (4.22% analizzate, 3.25% indice), 59 file
- **ID sorgente aggregati:** `NodeAff:Required:HardwareOrStorage`
- **Descrizione:** Assegna i Pod esclusivamente a nodi dotati di acceleratori hardware (es. GPU NVIDIA, Google TPU) o classi di disco ad alte prestazioni (es. SSD NVMe locali).
- **Note di realismo:** Presente in carichi AI/ML, transcodifica video e database ad alte prestazioni.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-gpu-workload
spec:
  replicas: 2
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: nvidia.com/gpu.present
                operator: In
                values:
                - "true"
      containers:
      - name: cuda-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con 2 nodi con etichetta nvidia.com/gpu.present=true e 4 nodi CPU generici.
  - *Setup workload:* Deployment con 3 repliche di carichi di calcolo ad alte prestazioni.
  - *Trigger / Stress:* Richiesta di risorse superiori alle capacità dei soli 2 nodi GPU.
  - *Comportamento atteso dello scheduler:* Le prime 2 repliche occupano i 2 nodi GPU. La terza replica va in Pending poiché non vi sono altri nodi con la label richiesta, evitando di occupare inutilmente nodi CPU.
  - *Metriche da raccogliere:* scheduler_pending_pods_events, node_gpu_utilization_ratio

### EXP-09: Pod Anti-Affinity Gerarchica Combinata (Hard Hostname + Soft Zone)

- **Frequenza verificata:** **23** repository (1.65% analizzate, 1.27% indice), 23 file
- **ID sorgente aggregati:** `PodAntiAff:Required:Hostname, PodAntiAff:Preferred:Zone, PodAntiAff:Preferred:Hostname, PROFILE-01, PROFILE-08`
- **Descrizione:** Strategia di posizionamento a due livelli: vieta tassativamente la compresenza di più repliche sullo stesso nodo (Hard Hostname) e cerca di distribuirle al meglio tra le diverse zone di disponibilità (Soft Zone).
- **Note di realismo:** Modello standard per database distribuiti e cluster k-v di produzione.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: <app>-hierarchical-anti-affinity
spec:
  serviceName: <app>
  replicas: 3
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - <app>
            topologyKey: kubernetes.io/hostname
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - <app>
              topologyKey: topology.kubernetes.io/zone
      containers:
      - name: datastore-node
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 6 nodi totali: 2 nodi in <zone-a>, 2 in <zone-b>, 2 in <zone-c>.
  - *Setup workload:* StatefulSet con 3 repliche.
  - *Trigger / Stress:* Simulazione del partizionamento di una zona di disponibilità.
  - *Comportamento atteso dello scheduler:* La regola hard forza la presenza di 1 solo Pod per nodo. La regola soft posiziona ciascuno dei 3 Pod in una zona differente (<zone-a>, <zone-b>, <zone-c>).
  - *Metriche da raccogliere:* scheduler_scoring_plugin_latency, cross_zone_high_availability_score

### EXP-11: Node Affinity Hard con PriorityClass Critica di Sistema

- **Frequenza verificata:** **19** repository (1.36% analizzate, 1.05% indice), 19 file
- **ID sorgente aggregati:** `NodeAff:Required:ControlPlaneOrRole, NodeAff:Required:CustomLabel, PROFILE-04, PROFILE-06`
- **Descrizione:** Assegna carichi ad altissima priorità a nodi dedicati. In caso di saturazione di tali nodi, la PriorityClass attiva il meccanismo di Preemption, sfrattando i Pod a priorità inferiore presenti sul nodo target.
- **Note di realismo:** Incontra i profili PROFILE-04 e PROFILE-06. Fondamentale per studiare le interazioni tra filtri di affinità e dinamiche di prelazione delle risorse.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-critical-system-workload
spec:
  replicas: 1
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      priorityClassName: system-node-critical
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: node-role.kubernetes.io/control-plane
                operator: Exists
      containers:
      - name: critical-agent
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* Cluster con 2 nodi control-plane saturi di Pod a priorità standard.
  - *Setup workload:* Deployment ad alta priorità (system-node-critical) con vincolo NodeAffinity hard verso il control-plane.
  - *Trigger / Stress:* Distribuzione del Pod su un nodo control-plane totalmente privo di risorse CPU/RAM residue.
  - *Comportamento atteso dello scheduler:* Lo scheduler esegue il filtro NodeAffinity selezionando solo i nodi control-plane. Identificata la mancanza di risorse, avvia la fase di Preemption sfrattando i Pod con priorità inferiore sui nodi di controllo.
  - *Metriche da raccogliere:* scheduler_pod_preemption_victims_total, preemption_scheduling_duration_seconds

### EXP-10: Node Affinity Hard Arch/OS abbinata a Pod Anti-Affinity Soft

- **Frequenza verificata:** **12** repository (0.86% analizzate, 0.66% indice), 12 file
- **ID sorgente aggregati:** `NodeAff:Required:ArchOrOS, PodAntiAff:Preferred:Hostname, PROFILE-02`
- **Descrizione:** Filtra i nodi per garantire l'esecutibilità del binario (architettura/OS) e successivamente applica uno scoring preferenziale per distanziare le repliche tra i nodi idonei.
- **Note di realismo:** Rilevato in PROFILE-02. Rappresenta una combinazione comunissima nei cluster cloud ibridi.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-arch-anti-affinity
spec:
  replicas: 4
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        nodeAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
            nodeSelectorTerms:
            - matchExpressions:
              - key: kubernetes.io/arch
                operator: In
                values:
                - amd64
        podAntiAffinity:
          preferredDuringSchedulingIgnoredDuringExecution:
          - weight: 100
            podAffinityTerm:
              labelSelector:
                matchExpressions:
                - key: app
                  operator: In
                  values:
                  - <app>
              topologyKey: kubernetes.io/hostname
      containers:
      - name: worker
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 3 nodi amd64 e 3 nodi arm64.
  - *Setup workload:* Deployment con 4 repliche.
  - *Trigger / Stress:* Schedulazione simultanea di 4 repliche su 3 nodi compatibili.
  - *Comportamento atteso dello scheduler:* I 3 nodi arm64 vengono scartati durante la fase Filter. Le 4 repliche vengono allocate sui 3 nodi amd64, posizionando 1 Pod su ciascun nodo ed il quarto Pod sul nodo con le migliori metriche di risorse residue.
  - *Metriche da raccogliere:* scheduler_filter_nodes_evaluated, pod_distribution_across_arch

### EXP-12: Pod Anti-Affinity Hard con TopologySpreadConstraints

- **Frequenza verificata:** **9** repository (0.64% analizzate, 0.50% indice), 9 file
- **ID sorgente aggregati:** `PodAntiAff:Required:Hostname, PROFILE-19, PROFILE-24`
- **Descrizione:** Combina l'isolamento rigido per host (nessun Pod sullo stesso host) con un vincolo di bilanciamento uniforme (TopologySpreadConstraints maxSkew=1) tra differenti zone di disponibilità.
- **Note di realismo:** Presente nei profili PROFILE-19 e PROFILE-24. Rappresenta uno scenario avanzato di potenziale sovrastima o blocco dello scheduler.
- **Template Kubernetes generalizzato:**

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: <app>-spread-and-anti-affinity
spec:
  replicas: 4
  selector:
    matchLabels:
      app: <app>
  template:
    metadata:
      labels:
        app: <app>
    spec:
      affinity:
        podAntiAffinity:
          requiredDuringSchedulingIgnoredDuringExecution:
          - labelSelector:
              matchExpressions:
              - key: app
                operator: In
                values:
                - <app>
            topologyKey: kubernetes.io/hostname
      topologySpreadConstraints:
      - maxSkew: 1
        topologyKey: topology.kubernetes.io/zone
        whenUnsatisfiable: DoNotSchedule
        labelSelector:
          matchExpressions:
          - key: app
            operator: In
            values:
            - <app>
      containers:
      - name: app-container
        image: <app-image>:<tag>
```
- **Blueprint sperimentale:**
  - *Topologia cluster:* 4 nodi distribuiti asimmetricamente: 3 nodi in <zone-a>, 1 nodo in <zone-b>.
  - *Setup workload:* Deployment di 4 repliche con entrambi i vincoli attivi.
  - *Trigger / Stress:* Schedulazione delle repliche su una topologia asimmetrica.
  - *Comportamento atteso dello scheduler:* Il vincolo TopologySpreadConstraint limita la <zone-a> a massimo 2 Pod (in caso di 2 Pod su <zone-b>). Avendo <zone-b> 1 solo nodo, quest'ultimo ospiterà 1 solo Pod per via dell'anti-affinity. Le repliche in eccesso vanno in Pending a causa dell'effetto combinato dei due filtri.
  - *Metriche da raccogliere:* scheduler_unschedulable_pods_breakdown, topology_spread_skew_ratio

### Suite sperimentale minima consigliata (AI)

1. **Saturazione e Blocco dello Scheduler via Anti-Affinity Hard** (`EXP-01`)
   - *Obiettivo:* Misurare la latenza dello scheduler e lo stato dei Pod quando il numero di repliche supera la capacità di nodi disponibili (PodAntiAffinity Hard).
   - *Sweep parametri:* Variare repliche R da 2 a 20 su un cluster fisso a 5 nodi.
2. **Confronto Prestazionale tra Hard Anti-Affinity e Soft Anti-Affinity** (`EXP-01, EXP-02`)
   - *Obiettivo:* Confrontare i tempi di schedulazione (Filter vs Score) ed il tasso di Pod collocati in Pending rispetto a quelli impacchettati sugli stessi nodi.
   - *Sweep parametri:* Test con R=10 repliche su 4 nodi, alternando vincolo Hard (required) e Soft (preferred) con vari pesi (weight=1, 50, 100).
3. **Filtro Multi-Architettura e Reazione ad Aumento di Carico** (`EXP-03, EXP-10`)
   - *Obiettivo:* Valutare l'efficienza della fase Filter in cluster eterogenei (amd64/arm64) sottoposti a saturazione progressiva delle risorse.
   - *Sweep parametri:* Cluster con 4 nodi amd64 e 4 nodi arm64; incremento repliche amd64 fino al 150% della capacità nodi.
4. **Interazione tra NodeAffinity e Prelazione ad Alta Priorità** (`EXP-04, EXP-11`)
   - *Obiettivo:* Analizzare il comportamento della fase di Preemption quando un Pod con PriorityClass elevata ha vincoli rigidi di affinità di nodo.
   - *Sweep parametri:* Saturazione dei nodi target con Pod Priority=0, injection di Pod con Priority=1000000 e NodeAffinity hard.
5. **Valutazione dell'Effetto Combinato tra PodAntiAffinity e TopologySpreadConstraints** (`EXP-09, EXP-12`)
   - *Obiettivo:* Rilevare conflitti di schedulazione e stalli causati dall'interazione tra vincoli di anti-affinità per host e vincoli di bilanciamento per zona.
   - *Sweep parametri:* Cluster a 3 zone con topologia sbilanciata (3, 2, 1 nodi per zona), incremento repliche da 3 a 9.

### Insight sulle combinazioni multi-vincolo (AI)

- L'uso combinato di PodAntiAffinity Required su Hostname e TopologySpreadConstraints con whenUnsatisfiable=DoNotSchedule genera frequentemente situazioni di stallo (Pending) in cluster asimmetrici, poiché i due plugin di Filter riducono drasticamente l'insieme dei nodi elegibili.
- L'associazione tra NodeAffinity Hard e PriorityClass ad elevata priorità (es. system-node-critical o system-cluster-critical) innesca la fase di Preemption circoscrivendola esclusivamente al sottoinsieme dei nodi selezionati, provocando lo sfratto ripetuto di Pod a priorità inferiore sui nodi specializzati.
- La combinazione di NodeAffinity Required (es. per architettura o nodepool) con PodAntiAffinity Preferred riduce sensibilmente lo spazio di ricerca dello scoring, poiché lo scheduler calcola le preferenze di posizionamento solo sui nodi che hanno superato il filtro rigido dell'affinità di nodo.

## 3. Pattern atomici ricorrenti — focus `affinity` (soglia >= 2 repository)

| ID Canonico | Categoria | Descrizione | Repo uniche | Concrete | % analizzate | % su focus | % indice | File | Oss. |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|
| `PodAntiAff:Required:Hostname` | PodAntiAffinity | PodAntiAffinity Required su Nodo (kubernetes.io/hostname) | 356 | 276 | 25.46% | 29.06% | 19.60% | 356 | 393 |
| `NodeAff:Required:CustomLabel` | NodeAffinity | NodeAffinity Required su Label nodo custom | 225 | 176 | 16.09% | 18.37% | 12.39% | 225 | 241 |
| `NodeAff:Required:ArchOrOS` | NodeAffinity | NodeAffinity Required su Architettura/OS | 201 | 172 | 14.38% | 16.41% | 11.07% | 201 | 213 |
| `NodeAff:Required:ControlPlaneOrRole` | NodeAffinity | NodeAffinity Required su Ruolo nodo (control-plane/worker) | 116 | 109 | 8.30% | 9.47% | 6.39% | 116 | 116 |
| `PodAff:Required:Hostname` | PodAffinity | PodAffinity Required su Nodo (kubernetes.io/hostname) | 77 | 52 | 5.51% | 6.29% | 4.24% | 77 | 82 |
| `NodeAff:Required:NodePoolOrInstance` | NodeAffinity | NodeAffinity Required su NodePool/Tipo istanza/Spot | 70 | 60 | 5.01% | 5.71% | 3.85% | 70 | 73 |
| `PodAntiAff:Preferred:Hostname` | PodAntiAffinity | PodAntiAffinity Preferred su Nodo (kubernetes.io/hostname) | 68 | 52 | 4.86% | 5.55% | 3.74% | 68 | 74 |
| `NodeAff:Required:Unspecified` | NodeAffinity | NodeAffinity Required su Selettore nodi generico/non specificato | 67 | 51 | 4.79% | 5.47% | 3.69% | 67 | 68 |
| `NodeAff:Required:HardwareOrStorage` | NodeAffinity | NodeAffinity Required su Hardware/GPU/Storage | 59 | 40 | 4.22% | 4.82% | 3.25% | 59 | 61 |
| `NodeAff:Required:ZoneOrRegion` | NodeAffinity | NodeAffinity Required su Zona/Regione | 45 | 21 | 3.22% | 3.67% | 2.48% | 45 | 50 |
| `NodeAff:Preferred:CustomLabel` | NodeAffinity | NodeAffinity Preferred su Label nodo custom | 26 | 11 | 1.86% | 2.12% | 1.43% | 26 | 26 |
| `PodAntiAff:Preferred:Zone` | PodAntiAffinity | PodAntiAffinity Preferred su Zona (topology.kubernetes.io/zone) | 23 | 22 | 1.65% | 1.88% | 1.27% | 23 | 25 |
| `PodAff:Required:Zone` | PodAffinity | PodAffinity Required su Zona (topology.kubernetes.io/zone) | 16 | 9 | 1.14% | 1.31% | 0.88% | 16 | 17 |
| `PodAntiAff:Required:OtherOrUnspecified` | PodAntiAffinity | PodAntiAffinity Required (topologyKey custom o non visibile) | 13 | 11 | 0.93% | 1.06% | 0.72% | 13 | 13 |
| `PodAntiAff:Preferred:OtherOrUnspecified` | PodAntiAffinity | PodAntiAffinity Preferred (topologyKey custom o non visibile) | 11 | 9 | 0.79% | 0.90% | 0.61% | 11 | 11 |
| `PodAff:Preferred:Hostname` | PodAffinity | PodAffinity Preferred su Nodo (kubernetes.io/hostname) | 10 | 8 | 0.72% | 0.82% | 0.55% | 10 | 11 |
| `NodeAff:Preferred:ControlPlaneOrRole` | NodeAffinity | NodeAffinity Preferred su Ruolo nodo (control-plane/worker) | 8 | 6 | 0.57% | 0.65% | 0.44% | 8 | 8 |
| `NodeAff:Preferred:ArchOrOS` | NodeAffinity | NodeAffinity Preferred su Architettura/OS | 7 | 7 | 0.50% | 0.57% | 0.39% | 7 | 7 |
| `NodeAff:Preferred:Unspecified` | NodeAffinity | NodeAffinity Preferred su Selettore nodi generico/non specificato | 6 | 4 | 0.43% | 0.49% | 0.33% | 6 | 6 |
| `NodeAff:Required:Templated` | NodeAffinity | NodeAffinity Required su Label nodo parametrizzata (template) | 5 | 0 | 0.36% | 0.41% | 0.28% | 5 | 5 |
| `PodAff:Required:OtherOrUnspecified` | PodAffinity | PodAffinity Required (topologyKey custom o non visibile) | 4 | 3 | 0.29% | 0.33% | 0.22% | 4 | 5 |
| `PodAntiAff:Required:Zone` | PodAntiAffinity | PodAntiAffinity Required su Zona (topology.kubernetes.io/zone) | 4 | 3 | 0.29% | 0.33% | 0.22% | 4 | 5 |
| `PodAntiAff:Required:Templated` | PodAntiAffinity | PodAntiAffinity Required templated | 4 | 0 | 0.29% | 0.33% | 0.22% | 4 | 4 |
| `PodAff:Preferred:Zone` | PodAffinity | PodAffinity Preferred su Zona (topology.kubernetes.io/zone) | 3 | 3 | 0.21% | 0.24% | 0.17% | 3 | 3 |
| `NodeAff:Preferred:NodePoolOrInstance` | NodeAffinity | NodeAffinity Preferred su NodePool/Tipo istanza/Spot | 2 | 2 | 0.14% | 0.16% | 0.11% | 2 | 2 |
| `PodAntiAff:Preferred:Templated` | PodAntiAffinity | PodAntiAffinity Preferred templated | 2 | 0 | 0.14% | 0.16% | 0.11% | 2 | 2 |

### 3.1 `PodAntiAff:Required:Hostname` — PodAntiAffinity Required su Nodo (kubernetes.io/hostname)

- **Frequenza:** **356** repository uniche (25.46% analizzate, 19.60% indice); di cui **276** con valori statici concreti e **80** in template/fixture/doc.
- **File / Osservazioni:** 356 file, 393 osservazioni.
- **Workload/risorse osservate:** `Deployment` (86), `StatefulSet` (50), `HelmRelease` (11), `Pod` (9), `Job` (8), `DaemonSet` (8), `KafkaNodePool` (3), `Cluster` (2)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (355 repo), `topology.kubernetes.io/hostname` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Imporre esclusività stretta (massimo 1 replica per nodo) tramite podAntiAffinity obbligatoria.
  - *Topologia cluster:* Cluster con N=3 nodi etichettati `kubernetes.io/hostname`.
  - *Trigger/Stress:* Scalare le repliche a N+1 (superiore al numero di nodi disponibili).
  - *Comportamento atteso:* Esattamente N pod vanno in Running (1 per nodo); l'(N+1)-esimo resta Pending indipendentemente da CPU/RAM libere.
  - *Metriche:* Numero massimo di pod Running (= N), Eventi FailedScheduling sull'eccedenza
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "StatefulSet | Deployment",
  "replicas": "N + 1 (es. 4 repliche su 3 nodi)",
  "affinity": {
    "podAntiAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": [
        {
          "topologyKey": "kubernetes.io/hostname",
          "labelSelector": {
            "matchLabels": {
              "app": "<workload-name>"
            }
          }
        }
      ]
    }
  }
}
```

### 3.2 `NodeAff:Required:CustomLabel` — NodeAffinity Required su Label nodo custom

- **Frequenza:** **225** repository uniche (16.09% analizzate, 12.39% indice); di cui **176** con valori statici concreti e **49** in template/fixture/doc.
- **File / Osservazioni:** 225 file, 241 osservazioni.
- **Workload/risorse osservate:** `Deployment` (38), `Pod` (27), `DaemonSet` (23), `Job` (13), `HelmRelease` (5), `CronJob` (5), `StatefulSet` (2), `RayService` (2)
- **Modificatori e opzioni presenti:** `operator=In` (138 repo), `operator=NotIn` (43 repo), `operator=Exists` (16 repo), `operator=DoesNotExist` (6 repo)
- **Chiavi `nodeAffinity`:** `kubernetes.io/hostname` (41 repo), `type` (20 repo), `kubernetes.io/e2e-az-name` (11 repo), `metadata.name` (9 repo), `node-type` (4 repo), `tier` (4 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (workload-pool In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `workload-pool` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "workload-pool",
                "operator": "In",
                "values": [
                  "dedicated"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.3 `NodeAff:Required:ArchOrOS` — NodeAffinity Required su Architettura/OS

- **Frequenza:** **201** repository uniche (14.38% analizzate, 11.07% indice); di cui **172** con valori statici concreti e **29** in template/fixture/doc.
- **File / Osservazioni:** 201 file, 213 osservazioni.
- **Workload/risorse osservate:** `Deployment` (88), `DaemonSet` (20), `Pod` (4), `Job` (3), `ClusterServiceVersion` (3), `HelmRelease` (2), `Kustomization` (2), `Rollout` (1)
- **Modificatori e opzioni presenti:** `operator=In` (179 repo), `operator=NotIn` (14 repo), `operator=DoesNotExist` (4 repo), `operator=Exists` (3 repo)
- **Chiavi `nodeAffinity`:** `kubernetes.io/os` (135 repo), `kubernetes.io/arch` (127 repo), `beta.kubernetes.io/arch` (4 repo), `node-role.kubernetes.io/control-plane` (3 repo), `eks.amazonaws.com/compute-type` (2 repo), `node-role.kubernetes.io/master` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (kubernetes.io/arch In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `kubernetes.io/arch` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "kubernetes.io/arch",
                "operator": "In",
                "values": [
                  "amd64",
                  "arm64"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.4 `NodeAff:Required:ControlPlaneOrRole` — NodeAffinity Required su Ruolo nodo (control-plane/worker)

- **Frequenza:** **116** repository uniche (8.30% analizzate, 6.39% indice); di cui **109** con valori statici concreti e **7** in template/fixture/doc.
- **File / Osservazioni:** 116 file, 116 osservazioni.
- **Workload/risorse osservate:** `DaemonSet` (21), `Deployment` (15), `HelmRelease` (15), `Job` (5), `CronJob` (2), `Application` (1), `MetalLB` (1), `FluentBit` (1)
- **Modificatori e opzioni presenti:** `operator=Exists` (74 repo), `operator=DoesNotExist` (24 repo), `operator=In` (13 repo), `operator=NotIn` (3 repo)
- **Chiavi `nodeAffinity`:** `node-role.kubernetes.io/control-plane` (84 repo), `node-role.kubernetes.io/master` (24 repo), `node-role.kubernetes.io/edge` (7 repo), `node-role.kubernetes.io/infra` (5 repo), `node-role.kubernetes.io/worker` (4 repo), `node-role.kubernetes.io/workload` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (node-role.kubernetes.io/control-plane Exists).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `node-role.kubernetes.io/control-plane` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "node-role.kubernetes.io/control-plane",
                "operator": "Exists"
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.5 `PodAff:Required:Hostname` — PodAffinity Required su Nodo (kubernetes.io/hostname)

- **Frequenza:** **77** repository uniche (5.51% analizzate, 4.24% indice); di cui **52** con valori statici concreti e **25** in template/fixture/doc.
- **File / Osservazioni:** 77 file, 82 osservazioni.
- **Workload/risorse osservate:** `Deployment` (17), `CronJob` (6), `Pod` (4), `StatefulSet` (4), `Job` (4), `MetalLB` (3), `HelmRelease` (2), `DaemonSet` (2)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (77 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Verificare la co-localizzazione forzata sullo stesso nodo con un pod compagno (es. sidecar/agent/daemon).
  - *Topologia cluster:* Cluster con N>=3 nodi; un pod target con label `<companion-label>` schedulato su un sottoinsieme dei nodi.
  - *Trigger/Stress:* Avviare prima o dopo il workload target, oppure eliminare i pod compagni da un nodo.
  - *Comportamento atteso:* I pod si schedulano esclusivamente sui nodi che ospitano almeno un pod `<companion-workload>` attivo; restano Pending se assente.
  - *Metriche:* Tasso di co-localizzazione sullo stesso hostname, Stato Pending in assenza del pod compagno
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 2,
  "affinity": {
    "podAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": [
        {
          "topologyKey": "kubernetes.io/hostname",
          "labelSelector": {
            "matchLabels": {
              "app": "<companion-workload>"
            }
          }
        }
      ]
    }
  }
}
```

### 3.6 `NodeAff:Required:NodePoolOrInstance` — NodeAffinity Required su NodePool/Tipo istanza/Spot

- **Frequenza:** **70** repository uniche (5.01% analizzate, 3.85% indice); di cui **60** con valori statici concreti e **10** in template/fixture/doc.
- **File / Osservazioni:** 70 file, 73 osservazioni.
- **Workload/risorse osservate:** `Deployment` (12), `DaemonSet` (9), `Pod` (3), `JobSet` (1), `KafkaNodePool` (1), `Rollout` (1), `Kustomization` (1), `Job` (1)
- **Modificatori e opzioni presenti:** `operator=In` (31 repo), `operator=NotIn` (25 repo), `operator=DoesNotExist` (7 repo), `operator=Exists` (3 repo), `operator={{ ternary "In" "NotIn" $rack }}` (1 repo)
- **Chiavi `nodeAffinity`:** `eks.amazonaws.com/compute-type` (18 repo), `node.kubernetes.io/instance-type` (12 repo), `karpenter.sh/nodepool` (9 repo), `doks.digitalocean.com/node-pool` (8 repo), `cloud.google.com/gke-nodepool` (3 repo), `cloud.google.com/gke-spot` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (node.kubernetes.io/instance-type In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `node.kubernetes.io/instance-type` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "node.kubernetes.io/instance-type",
                "operator": "In",
                "values": [
                  "pool-compute"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.7 `PodAntiAff:Preferred:Hostname` — PodAntiAffinity Preferred su Nodo (kubernetes.io/hostname)

- **Frequenza:** **68** repository uniche (4.86% analizzate, 3.74% indice); di cui **52** con valori statici concreti e **16** in template/fixture/doc.
- **File / Osservazioni:** 68 file, 74 osservazioni.
- **Workload/risorse osservate:** `Deployment` (15), `Pod` (5), `Cluster` (2), `Elasticsearch` (2), `StatefulSet` (2), `Topology` (1), `Rollout` (1), `ControllerRevision` (1)
- **Modificatori e opzioni presenti:** `weight=100` (49 repo), `weight=1` (8 repo), `weight=30` (1 repo), `weight=5` (1 repo), `weight=50` (1 repo), `weight=[100, 50, 5, 1]` (1 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (68 repo)
- **Pesi (`weight`):** `100` (49 repo), `1` (8 repo), `30` (1 repo), `5` (1 repo), `50` (1 repo), `[100, 50, 5, 1]` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare la dispersione preferenziale (best-effort) tra nodi con peso configurabile (tipicamente 100 o 1).
  - *Topologia cluster:* Cluster con N=3 nodi; 1 nodo con maggiore disponibilità o affinity preferenziale concorrente.
  - *Trigger/Stress:* Scalare oltre N repliche o combinare con altri plugin di scoring.
  - *Comportamento atteso:* I primi N pod tendono a distribuirsi su nodi distinti; i successivi coesistono sullo stesso nodo senza restare Pending.
  - *Metriche:* Varianza del numero di pod per nodo, Confronto distribuzione con peso 1 vs 100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 5,
  "affinity": {
    "podAntiAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "podAffinityTerm": {
            "topologyKey": "kubernetes.io/hostname",
            "labelSelector": {
              "matchLabels": {
                "app": "<workload-name>"
              }
            }
          }
        }
      ]
    }
  }
}
```

### 3.8 `NodeAff:Required:Unspecified` — NodeAffinity Required su Selettore nodi generico/non specificato

- **Frequenza:** **67** repository uniche (4.79% analizzate, 3.69% indice); di cui **51** con valori statici concreti e **16** in template/fixture/doc.
- **File / Osservazioni:** 67 file, 68 osservazioni.
- **Workload/risorse osservate:** `Deployment` (25), `DaemonSet` (4), `HelmRelease` (2), `Pod` (2), `ClusterServiceVersion` (2), `AgentgatewayParameters` (1), `RedisReplication` (1), `RuntimeComponent` (1)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (workload-pool In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `workload-pool` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "workload-pool",
                "operator": "In",
                "values": [
                  "dedicated"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.9 `NodeAff:Required:HardwareOrStorage` — NodeAffinity Required su Hardware/GPU/Storage

- **Frequenza:** **59** repository uniche (4.22% analizzate, 3.25% indice); di cui **40** con valori statici concreti e **19** in template/fixture/doc.
- **File / Osservazioni:** 59 file, 61 osservazioni.
- **Workload/risorse osservate:** `DaemonSet` (12), `HelmRelease` (8), `Pod` (4), `Deployment` (3), `BanyanDB` (1), `MPIJob` (1), `PyTorchJob` (1), `GitGarbageCollection` (1)
- **Modificatori e opzioni presenti:** `operator=In` (43 repo), `operator=Exists` (11 repo), `operator=DoesNotExist` (1 repo), `operator=NotIn` (1 repo)
- **Chiavi `nodeAffinity`:** `disktype` (15 repo), `nvidia.com/gpu.present` (9 repo), `cloud.google.com/gke-accelerator` (6 repo), `feature.node.kubernetes.io/custom-intel-gpu` (5 repo), `nvidia.com/gpu.product` (5 repo), `nvidia.com/gpu` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (hardware.example/accelerator In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `hardware.example/accelerator` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "hardware.example/accelerator",
                "operator": "In",
                "values": [
                  "gpu"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.10 `NodeAff:Required:ZoneOrRegion` — NodeAffinity Required su Zona/Regione

- **Frequenza:** **45** repository uniche (3.22% analizzate, 2.48% indice); di cui **21** con valori statici concreti e **24** in template/fixture/doc.
- **File / Osservazioni:** 45 file, 50 osservazioni.
- **Workload/risorse osservate:** `Deployment` (5), `Pod` (3), `StatefulSet` (2), `Elasticsearch` (2), `MetalLB` (2), `ClickHouseInstallation` (1), `Topology` (1), `Job` (1)
- **Modificatori e opzioni presenti:** `operator=In` (29 repo), `operator=Exists` (2 repo)
- **Chiavi `nodeAffinity`:** `topology.kubernetes.io/zone` (35 repo), `zone` (6 repo), `failure-domain.beta.kubernetes.io/zone` (2 repo), `topology.kubernetes.io/region` (2 repo), `bigdata/role` (1 repo), `cloud.google.com/machine-family` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (topology.kubernetes.io/zone In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `topology.kubernetes.io/zone` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "topology.kubernetes.io/zone",
                "operator": "In",
                "values": [
                  "zone-a",
                  "zone-b"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.11 `NodeAff:Preferred:CustomLabel` — NodeAffinity Preferred su Label nodo custom

- **Frequenza:** **26** repository uniche (1.86% analizzate, 1.43% indice); di cui **11** con valori statici concreti e **15** in template/fixture/doc.
- **File / Osservazioni:** 26 file, 26 osservazioni.
- **Workload/risorse osservate:** `Deployment` (7), `StatefulSet` (1), `Job` (1), `CronJob` (1), `PipelinePodsTemplate` (1), `DaemonSet` (1), `Pod` (1), `Domain` (1)
- **Modificatori e opzioni presenti:** `operator=In` (22 repo), `weight=1` (18 repo), `weight=100` (5 repo), `operator=Gt` (1 repo), `operator=NotIn` (1 repo), `weight=90` (1 repo)
- **Pesi (`weight`):** `1` (18 repo), `100` (5 repo), `90` (1 repo)
- **Chiavi `nodeAffinity`:** `another-node-label-key` (12 repo), `kubernetes.io/hostname` (2 repo), `arch` (1 repo), `cloud.google.com/machine-family` (1 repo), `easycorp.io/cpu-spec` (1 repo), `kubernetes.azure.com/scalesetpriority` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred (workload-tier In, weight configurabile).
  - *Topologia cluster:* Cluster eterogeneo con nodi etichettati `workload-tier` e nodi privi dell'etichetta.
  - *Trigger/Stress:* Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.
  - *Comportamento atteso:* I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.
  - *Metriche:* Distribuzione pod tra nodi preferiti e secondari, Impatto di weight=1 vs weight=100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 4,
  "affinity": {
    "nodeAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "preference": {
            "matchExpressions": [
              {
                "key": "workload-tier",
                "operator": "In",
                "values": [
                  "preferred"
                ]
              }
            ]
          }
        }
      ]
    }
  }
}
```

### 3.12 `PodAntiAff:Preferred:Zone` — PodAntiAffinity Preferred su Zona (topology.kubernetes.io/zone)

- **Frequenza:** **23** repository uniche (1.65% analizzate, 1.27% indice); di cui **22** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 23 file, 25 osservazioni.
- **Workload/risorse osservate:** `StatefulSet` (2), `Pod` (2), `Deployment` (2), `Rollout` (1), `PipelinePodsTemplate` (1), `Kiali` (1), `Cluster` (1)
- **Modificatori e opzioni presenti:** `weight=100` (17 repo), `weight=70` (2 repo), `weight=1` (1 repo), `weight=[100, 99]` (1 repo), `weight=[50, 10, 1]` (1 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (13 repo), `failure-domain.beta.kubernetes.io/zone` (10 repo)
- **Pesi (`weight`):** `100` (17 repo), `70` (2 repo), `1` (1 repo), `[100, 99]` (1 repo), `[50, 10, 1]` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Preferred:Zone` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "podAntiAffinity": {
    "preferredDuringSchedulingIgnoredDuringExecution": [
      {
        "podAffinityTerm": {
          "topologyKey": "failure-domain.beta.kubernetes.io/zone"
        },
        "weight": 100
      }
    ]
  }
}
```

### 3.13 `PodAff:Required:Zone` — PodAffinity Required su Zona (topology.kubernetes.io/zone)

- **Frequenza:** **16** repository uniche (1.14% analizzate, 0.88% indice); di cui **9** con valori statici concreti e **7** in template/fixture/doc.
- **File / Osservazioni:** 16 file, 17 osservazioni.
- **Workload/risorse osservate:** `Pod` (4), `MongoDB` (2), `PipelinePodsTemplate` (1), `Kiali` (1), `DisaggregatedSet` (1), `Cluster` (1)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (9 repo), `failure-domain.beta.kubernetes.io/zone` (7 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAff:Required:Zone` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "podAffinity": {
    "requiredDuringSchedulingIgnoredDuringExecution": [
      {
        "labelSelector": {
          "matchLabels": {
            "color": "blue"
          }
        },
        "topologyKey": "topology.kubernetes.io/zone",
        "namespaces": [
          "sched-1",
          "sched-0"
        ]
      }
    ]
  }
}
```

### 3.14 `PodAntiAff:Required:OtherOrUnspecified` — PodAntiAffinity Required (topologyKey custom o non visibile)

- **Frequenza:** **13** repository uniche (0.93% analizzate, 0.72% indice); di cui **11** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 13 file, 13 osservazioni.
- **Workload/risorse osservate:** `MongoDB` (1), `Deployment` (1)
- **Valori `topologyKey`:** `kubernetes.io/os` (2 repo), `.Values.affinity.podAntiAffinity.topologyKey` (1 repo), `.Values.ha.antiAffinity.topologyKey` (1 repo), `nodeId` (1 repo), `rack` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Required:OtherOrUnspecified` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "affinity": "template_conditional"
}
```

### 3.15 `PodAntiAff:Preferred:OtherOrUnspecified` — PodAntiAffinity Preferred (topologyKey custom o non visibile)

- **Frequenza:** **11** repository uniche (0.79% analizzate, 0.61% indice); di cui **9** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 11 file, 11 osservazioni.
- **Workload/risorse osservate:** `StatefulSet` (1), `Cluster` (1), `MongoDB` (1)
- **Modificatori e opzioni presenti:** `weight=10` (1 repo), `weight=100` (1 repo), `weight=30` (1 repo), `weight=50` (1 repo)
- **Valori `topologyKey`:** `.Values.ha.antiAffinity.topologyKey` (1 repo)
- **Pesi (`weight`):** `10` (1 repo), `100` (1 repo), `30` (1 repo), `50` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Preferred:OtherOrUnspecified` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "affinity": "template_conditional"
}
```

### 3.16 `PodAff:Preferred:Hostname` — PodAffinity Preferred su Nodo (kubernetes.io/hostname)

- **Frequenza:** **10** repository uniche (0.72% analizzate, 0.55% indice); di cui **8** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 10 file, 11 osservazioni.
- **Workload/risorse osservate:** `Deployment` (5)
- **Modificatori e opzioni presenti:** `weight=100` (4 repo), `weight=1` (3 repo), `weight=50` (1 repo)
- **Valori `topologyKey`:** `kubernetes.io/hostname` (10 repo)
- **Pesi (`weight`):** `100` (4 repo), `1` (3 repo), `50` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAff:Preferred:Hostname` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "podAffinity": {
    "preferredDuringSchedulingIgnoredDuringExecution": [
      {
        "weight": 100,
        "podAffinityTerm": {
          "labelSelector": {
            "matchExpressions": [
              {
                "key": "workload-type",
                "operator": "In",
                "values": [
                  "cpu-only-{{ .Values.trainingConfig.jobName }}"
                ]
              }
            ]
          },
          "topologyKey": "kubernetes.io/hostname"
        }
      }
    ]
  }
}
```

### 3.17 `NodeAff:Preferred:ControlPlaneOrRole` — NodeAffinity Preferred su Ruolo nodo (control-plane/worker)

- **Frequenza:** **8** repository uniche (0.57% analizzate, 0.44% indice); di cui **6** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 8 file, 8 osservazioni.
- **Workload/risorse osservate:** `Deployment` (4), `ClusterServiceVersion` (1)
- **Modificatori e opzioni presenti:** `weight=100` (4 repo), `operator=Exists` (3 repo), `operator=DoesNotExist` (2 repo), `weight=1` (2 repo), `operator=In` (1 repo), `weight=50` (1 repo), `weight=[50, 100]` (1 repo)
- **Pesi (`weight`):** `100` (4 repo), `1` (2 repo), `50` (1 repo), `[50, 100]` (1 repo)
- **Chiavi `nodeAffinity`:** `node-role.kubernetes.io/control-plane` (5 repo), `node-role.kubernetes.io/infra` (2 repo), `node-role.kubernetes.io/master` (2 repo), `['hypershift.openshift.io/control-plane', 'hypershift.openshift.io/cluster']` (1 repo), `node-role.kubernetes.io/worker` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred (node-role.kubernetes.io/worker Exists, weight configurabile).
  - *Topologia cluster:* Cluster eterogeneo con nodi etichettati `node-role.kubernetes.io/worker` e nodi privi dell'etichetta.
  - *Trigger/Stress:* Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.
  - *Comportamento atteso:* I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.
  - *Metriche:* Distribuzione pod tra nodi preferiti e secondari, Impatto di weight=1 vs weight=100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 4,
  "affinity": {
    "nodeAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "preference": {
            "matchExpressions": [
              {
                "key": "node-role.kubernetes.io/worker",
                "operator": "Exists"
              }
            ]
          }
        }
      ]
    }
  }
}
```

### 3.18 `NodeAff:Preferred:ArchOrOS` — NodeAffinity Preferred su Architettura/OS

- **Frequenza:** **7** repository uniche (0.50% analizzate, 0.39% indice); di cui **7** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 7 file, 7 osservazioni.
- **Workload/risorse osservate:** `Deployment` (4), `Pod` (1)
- **Modificatori e opzioni presenti:** `operator=In` (6 repo), `weight=1` (3 repo), `weight=3` (3 repo), `weight=2` (1 repo)
- **Pesi (`weight`):** `1` (3 repo), `3` (3 repo), `2` (1 repo)
- **Chiavi `nodeAffinity`:** `kubernetes.io/arch` (5 repo), `beta.kubernetes.io/arch` (1 repo), `kubernetes.io/os` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred (workload-tier In, weight configurabile).
  - *Topologia cluster:* Cluster eterogeneo con nodi etichettati `workload-tier` e nodi privi dell'etichetta.
  - *Trigger/Stress:* Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.
  - *Comportamento atteso:* I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.
  - *Metriche:* Distribuzione pod tra nodi preferiti e secondari, Impatto di weight=1 vs weight=100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 4,
  "affinity": {
    "nodeAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "preference": {
            "matchExpressions": [
              {
                "key": "workload-tier",
                "operator": "In",
                "values": [
                  "preferred"
                ]
              }
            ]
          }
        }
      ]
    }
  }
}
```

### 3.19 `NodeAff:Preferred:Unspecified` — NodeAffinity Preferred su Selettore nodi generico/non specificato

- **Frequenza:** **6** repository uniche (0.43% analizzate, 0.33% indice); di cui **4** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 6 file, 6 osservazioni.
- **Workload/risorse osservate:** `Deployment` (3)
- **Modificatori e opzioni presenti:** `weight=2` (2 repo)
- **Pesi (`weight`):** `2` (2 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred (workload-tier In, weight configurabile).
  - *Topologia cluster:* Cluster eterogeneo con nodi etichettati `workload-tier` e nodi privi dell'etichetta.
  - *Trigger/Stress:* Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.
  - *Comportamento atteso:* I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.
  - *Metriche:* Distribuzione pod tra nodi preferiti e secondari, Impatto di weight=1 vs weight=100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 4,
  "affinity": {
    "nodeAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "preference": {
            "matchExpressions": [
              {
                "key": "workload-tier",
                "operator": "In",
                "values": [
                  "preferred"
                ]
              }
            ]
          }
        }
      ]
    }
  }
}
```

### 3.20 `NodeAff:Required:Templated` — NodeAffinity Required su Label nodo parametrizzata (template)

- **Frequenza:** **5** repository uniche (0.36% analizzate, 0.28% indice); di cui **0** con valori statici concreti e **5** in template/fixture/doc.
- **File / Osservazioni:** 5 file, 5 osservazioni.
- **Workload/risorse osservate:** `CacheServer` (1)
- **Modificatori e opzioni presenti:** `operator=In` (4 repo)
- **Chiavi `nodeAffinity`:** `$NODEPOOL_SELECTOR` (1 repo), `{{ $.Values.Spec.Affinity.Key }}` (1 repo), `{{ $k }}` (1 repo), `{{ .Values.nodeAffinity.key }}` (1 repo), `{{ include "amazon-ec2-metadata-mock.nodeSelectorTermsArch" . | quote }}` (1 repo), `{{ include "amazon-ec2-metadata-mock.nodeSelectorTermsOs" . | quote }}` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Testare il filtraggio hard dei nodi tramite nodeAffinity (workload-pool In).
  - *Topologia cluster:* Cluster eterogeneo con parte dei nodi etichettata `workload-pool` e parte priva dell'etichetta (o con valore escluso).
  - *Trigger/Stress:* Saturare i nodi compatibili lasciando risorse libere solo sui nodi non corrispondenti.
  - *Comportamento atteso:* I pod vengono confinati ai soli nodi idonei; al loro esaurimento vanno Pending pur essendoci capacità libera altrove.
  - *Metriche:* Percentuale di pod sui nodi target (attesa 100%), Pending rate a saturazione del pool
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 3,
  "affinity": {
    "nodeAffinity": {
      "requiredDuringSchedulingIgnoredDuringExecution": {
        "nodeSelectorTerms": [
          {
            "matchExpressions": [
              {
                "key": "workload-pool",
                "operator": "In",
                "values": [
                  "dedicated"
                ]
              }
            ]
          }
        ]
      }
    }
  }
}
```

### 3.21 `PodAff:Required:OtherOrUnspecified` — PodAffinity Required (topologyKey custom o non visibile)

- **Frequenza:** **4** repository uniche (0.29% analizzate, 0.22% indice); di cui **3** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 4 file, 5 osservazioni.
- **Workload/risorse osservate:** `Deployment` (2)
- **Valori `topologyKey`:** `node-name` (1 repo), `topology.disk.hwameistor.io/node` (1 repo), `topology.luscsi.luskits.io/node` (1 repo), `your-topology-key` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAff:Required:OtherOrUnspecified` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "requiredDuringSchedulingIgnoredDuringExecution": [
    {
      "topologyKey": "your-topology-key",
      "matchLabelKeys": [
        "nvidia.com/dynamo-graph-deployment-name"
      ]
    }
  ]
}
```

### 3.22 `PodAntiAff:Required:Zone` — PodAntiAffinity Required su Zona (topology.kubernetes.io/zone)

- **Frequenza:** **4** repository uniche (0.29% analizzate, 0.22% indice); di cui **3** con valori statici concreti e **1** in template/fixture/doc.
- **File / Osservazioni:** 4 file, 5 osservazioni.
- **Workload/risorse osservate:** `Deployment` (1), `DeploymentConfig` (1)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (4 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Required:Zone` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "podAntiAffinity": "requiredDuringSchedulingIgnoredDuringExecution"
}
```

### 3.23 `PodAntiAff:Required:Templated` — PodAntiAffinity Required templated

- **Frequenza:** **4** repository uniche (0.29% analizzate, 0.22% indice); di cui **0** con valori statici concreti e **4** in template/fixture/doc.
- **File / Osservazioni:** 4 file, 4 osservazioni.
- **Workload/risorse osservate:** `Deployment` (2)
- **Valori `topologyKey`:** `{{ .Values.docsapi.topologyKey }}` (1 repo), `{{ .Values.podAntiAffinity.topologyKey }}` (1 repo), `{{ .Values.proxy.podAntiAffinity.topology }}` (1 repo), `{{ .Values.topologyKey }}` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Required:Templated` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "excerpt": "requiredDuringSchedulingIgnoredDuringExecution:\n- labelSelector:\n    matchExpressions:\n    - key: app\n      operator: In\n      values:\n      - people-server\n  topologyKey: {{ .Values.podAntiAffinity.topologyKey }}"
}
```

### 3.24 `PodAff:Preferred:Zone` — PodAffinity Preferred su Zona (topology.kubernetes.io/zone)

- **Frequenza:** **3** repository uniche (0.21% analizzate, 0.17% indice); di cui **3** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 3 file, 3 osservazioni.
- **Workload/risorse osservate:** `Deployment` (1)
- **Modificatori e opzioni presenti:** `weight=100` (3 repo)
- **Valori `topologyKey`:** `topology.kubernetes.io/zone` (3 repo)
- **Pesi (`weight`):** `100` (3 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAff:Preferred:Zone` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "podAntiAffinity": "preferredDuringSchedulingIgnoredDuringExecution"
}
```

### 3.25 `NodeAff:Preferred:NodePoolOrInstance` — NodeAffinity Preferred su NodePool/Tipo istanza/Spot

- **Frequenza:** **2** repository uniche (0.14% analizzate, 0.11% indice); di cui **2** con valori statici concreti e **0** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Modificatori e opzioni presenti:** `weight=100` (2 repo), `operator=In` (1 repo), `operator=NotIn` (1 repo)
- **Pesi (`weight`):** `100` (2 repo)
- **Chiavi `nodeAffinity`:** `cloud.google.com/gke-preemptible` (1 repo), `cloud.google.com/gke-spot` (1 repo), `instance-type` (1 repo), `karpenter.sh/capacity-type` (1 repo), `kubernetes.azure.com/scalesetpriority` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Valutare lo scoring preferenziale dei nodi tramite nodeAffinity preferred (node.kubernetes.io/instance-type In, weight configurabile).
  - *Topologia cluster:* Cluster eterogeneo con nodi etichettati `node.kubernetes.io/instance-type` e nodi privi dell'etichetta.
  - *Trigger/Stress:* Saturare prima i nodi preferiti e verificare il fallback sui nodi rimanenti.
  - *Comportamento atteso:* I primi pod vengono allocati sui nodi preferiti; all'esaurimento di questi, le repliche successive vengono schedulate sui nodi restanti senza blocco.
  - *Metriche:* Distribuzione pod tra nodi preferiti e secondari, Impatto di weight=1 vs weight=100
  - *Specifica parametrica di riferimento:*

```json
{
  "kind": "Deployment",
  "replicas": 4,
  "affinity": {
    "nodeAffinity": {
      "preferredDuringSchedulingIgnoredDuringExecution": [
        {
          "weight": 100,
          "preference": {
            "matchExpressions": [
              {
                "key": "node.kubernetes.io/instance-type",
                "operator": "In",
                "values": [
                  "pool-compute"
                ]
              }
            ]
          }
        }
      ]
    }
  }
}
```

### 3.26 `PodAntiAff:Preferred:Templated` — PodAntiAffinity Preferred templated

- **Frequenza:** **2** repository uniche (0.14% analizzate, 0.11% indice); di cui **0** con valori statici concreti e **2** in template/fixture/doc.
- **File / Osservazioni:** 2 file, 2 osservazioni.
- **Modificatori e opzioni presenti:** `weight={{ .Values.podAntiAffinity.weight }}` (1 repo)
- **Valori `topologyKey`:** `{{ .Values.podAntiAffinity.topologyKey }}` (1 repo), `{{ .Values.proxy.podAntiAffinity.topology }}` (1 repo)
- **Pesi (`weight`):** `{{ .Values.podAntiAffinity.weight }}` (1 repo)
- **Specifiche per scenario sperimentale riproducibile:**
  - *Obiettivo:* Riprodurre il pattern `PodAntiAff:Preferred:Templated` con i parametri osservati.
  - *Topologia cluster:* Cluster standard a 3 nodi su 2-3 zone.
  - *Trigger/Stress:* Variare repliche e disponibilità dei domini per verificare filtraggio e scoring.
  - *Comportamento atteso:* Comportamento coerente con i parametri dichiarati.
  - *Metriche:* Pod Running/Pending, Distribuzione per nodo/zona
  - *Specifica parametrica di riferimento:*

```json
{
  "excerpt": "preferredDuringSchedulingIgnoredDuringExecution:\n- podAffinityTerm:\n    labelSelector:\n      matchExpressions:\n      - key: app\n        operator: In\n        values:\n        - people-server\n    topologyKey: {{ .Values.podAntiAffinity.topologyKey }}\n  weight: {{ .Values.podAntiAffinity.weight }}"
}
```

## 4. Profili composti ricorrenti che coinvolgono `affinity` (combinazioni multi-vincolo nello stesso file)

Questi profili catturano come i vincoli vengono **combinati insieme** su un singolo workload o manifest, elemento essenziale per generare scenari sperimentali realistici non isolati.

| Profilo | Combinazione di pattern atomici | Repo uniche | Concrete | % analizzate | % indice | File |
|---|---|---:|---:|---:|---:|---:|
| `PROFILE-01` | `PodAntiAff:Preferred:Hostname` + `PodAntiAff:Required:Hostname` | 14 | 9 | 1.00% | 0.77% | 14 |
| `PROFILE-02` | `NodeAff:Required:ArchOrOS` + `PodAntiAff:Preferred:Hostname` | 12 | 12 | 0.86% | 0.66% | 12 |
| `PROFILE-03` | `NodeAff:Required:ArchOrOS` + `Priority:Assign:system-node-critical` | 11 | 9 | 0.79% | 0.61% | 11 |
| `PROFILE-04` | `NodeAff:Required:ControlPlaneOrRole` + `Priority:Assign:system-cluster-critical` | 10 | 9 | 0.72% | 0.55% | 10 |
| `PROFILE-05` | `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` | 10 | 9 | 0.72% | 0.55% | 10 |
| `PROFILE-06` | `NodeAff:Required:CustomLabel` + `Priority:Assign:system-node-critical` | 9 | 9 | 0.64% | 0.50% | 9 |
| `PROFILE-07` | `NodeAff:Required:NodePoolOrInstance` + `Priority:Assign:system-node-critical` | 9 | 6 | 0.64% | 0.50% | 9 |
| `PROFILE-08` | `PodAntiAff:Preferred:Zone` + `PodAntiAff:Required:Hostname` | 9 | 9 | 0.64% | 0.50% | 9 |
| `PROFILE-09` | `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:CustomLabel` | 7 | 7 | 0.50% | 0.39% | 7 |
| `PROFILE-10` | `NodeAff:Required:HardwareOrStorage` + `Priority:Assign:system-node-critical` | 7 | 7 | 0.50% | 0.39% | 7 |
| `PROFILE-11` | `NodeAff:Required:CustomLabel` + `PodAntiAff:Preferred:Hostname` | 6 | 6 | 0.43% | 0.33% | 6 |
| `PROFILE-12` | `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `Priority:Assign:system-node-critical` | 6 | 4 | 0.43% | 0.33% | 6 |
| `PROFILE-13` | `NodeAff:Preferred:ArchOrOS` + `NodeAff:Required:ArchOrOS` | 5 | 5 | 0.36% | 0.28% | 5 |
| `PROFILE-14` | `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:ZoneOrRegion` | 5 | 0 | 0.36% | 0.28% | 5 |
| `PROFILE-15` | `NodeAff:Preferred:CustomLabel` + `PodAntiAff:Required:Hostname` | 5 | 3 | 0.36% | 0.28% | 5 |
| `PROFILE-16` | `NodeAff:Required:ControlPlaneOrRole` + `TSC:Hard:Hostname:maxSkew=1` | 5 | 5 | 0.36% | 0.28% | 5 |
| `PROFILE-17` | `PodAntiAff:Preferred:OtherOrUnspecified` + `PodAntiAff:Required:OtherOrUnspecified` | 5 | 4 | 0.36% | 0.28% | 5 |
| `PROFILE-18` | `PodAntiAff:Required:Hostname` + `Priority:Assign:system-node-critical` | 5 | 5 | 0.36% | 0.28% | 5 |
| `PROFILE-19` | `PodAntiAff:Required:Hostname` + `TSC:Hard:Zone:maxSkew=1` | 5 | 4 | 0.36% | 0.28% | 5 |
| `PROFILE-20` | `NodeAff:Required:ArchOrOS` + `Priority:Assign:custom-high` | 4 | 1 | 0.29% | 0.22% | 4 |
| `PROFILE-21` | `NodeAff:Required:CustomLabel` + `PodAntiAff:Required:Hostname` | 4 | 2 | 0.29% | 0.22% | 4 |
| `PROFILE-22` | `NodeAff:Required:Unspecified` + `PodAntiAff:Required:Hostname` | 4 | 4 | 0.29% | 0.22% | 4 |
| `PROFILE-23` | `PodAntiAff:Preferred:Hostname` + `PodAntiAff:Required:Hostname` + `Priority:Assign:templated` | 4 | 3 | 0.29% | 0.22% | 4 |
| `PROFILE-24` | `PodAntiAff:Required:Hostname` + `TSC:Soft:Zone:maxSkew=1` | 4 | 3 | 0.29% | 0.22% | 4 |
| `PROFILE-25` | `NodeAff:Required:ArchOrOS` + `Priority:Assign:unspecified` | 3 | 3 | 0.21% | 0.17% | 3 |
| `PROFILE-26` | `NodeAff:Required:ControlPlaneOrRole` + `PodAntiAff:Required:Hostname` | 3 | 3 | 0.21% | 0.17% | 3 |
| `PROFILE-27` | `NodeAff:Required:CustomLabel` + `Priority:Assign:custom-high` | 3 | 2 | 0.21% | 0.17% | 3 |
| `PROFILE-28` | `NodeAff:Required:NodePoolOrInstance` + `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `TSC:Hard:Zone:maxSkew=1` | 3 | 3 | 0.21% | 0.17% | 3 |
| `PROFILE-29` | `NodeAff:Required:ZoneOrRegion` + `PodAntiAff:Preferred:Hostname` | 3 | 2 | 0.21% | 0.17% | 3 |
| `PROFILE-30` | `PodAff:Required:Hostname` + `PodAntiAff:Preferred:Hostname` | 3 | 2 | 0.21% | 0.17% | 3 |
| `PROFILE-31` | `PodAntiAff:Required:Hostname` + `Priority:Assign:custom-high` | 3 | 3 | 0.21% | 0.17% | 3 |
| `PROFILE-32` | `PodAntiAff:Required:Hostname` + `Priority:Assign:templated` | 3 | 2 | 0.21% | 0.17% | 3 |
| `PROFILE-33` | `PodAntiAff:Required:Hostname` + `TSC:Hard:Hostname:maxSkew=1` | 3 | 3 | 0.21% | 0.17% | 3 |
| `PROFILE-34` | `NodeAff:Preferred:ControlPlaneOrRole` + `NodeAff:Required:ControlPlaneOrRole` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-35` | `NodeAff:Preferred:ControlPlaneOrRole` + `PodAntiAff:Required:Hostname` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-36` | `NodeAff:Required:ArchOrOS` + `PodAntiAff:Preferred:Zone` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-37` | `NodeAff:Required:ArchOrOS` + `PodAntiAff:Required:Hostname` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-38` | `NodeAff:Required:ArchOrOS` + `Priority:Assign:custom-named` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-39` | `NodeAff:Required:ArchOrOS` + `Priority:Assign:templated` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-40` | `NodeAff:Required:ControlPlaneOrRole` + `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `Priority:Assign:system-node-critical` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-41` | `NodeAff:Required:ControlPlaneOrRole` + `Priority:Assign:system-node-critical` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-42` | `NodeAff:Required:CustomLabel` + `NodeAff:Required:HardwareOrStorage` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-43` | `NodeAff:Required:CustomLabel` + `PodAff:Required:Hostname` + `PodAntiAff:Preferred:Hostname` + `PodAntiAff:Required:Hostname` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-44` | `NodeAff:Required:CustomLabel` + `PodAff:Required:Hostname` + `PodAntiAff:Required:Hostname` + `Priority:Assign:custom-high` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-45` | `NodeAff:Required:CustomLabel` + `PodAntiAff:Required:Hostname` + `Priority:Assign:system-node-critical` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-46` | `NodeAff:Required:CustomLabel` + `Priority:Assign:custom-named` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-47` | `NodeAff:Required:CustomLabel` + `Priority:Assign:unspecified` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-48` | `NodeAff:Required:CustomLabel` + `TSC:Hard:Zone:maxSkew=1` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-49` | `NodeAff:Required:Unspecified` + `PodAntiAff:Preferred:OtherOrUnspecified` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-50` | `NodeAff:Required:Unspecified` + `Priority:Assign:templated` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-51` | `NodeAff:Required:Unspecified` + `TSC:Soft:Hostname:maxSkew=1` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-52` | `NodeAff:Required:ZoneOrRegion` + `PodAntiAff:Required:Hostname` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-53` | `NodeAff:Required:ZoneOrRegion` + `TSC:Hard:Zone:maxSkew=1` | 2 | 0 | 0.14% | 0.11% | 2 |
| `PROFILE-54` | `PodAff:Required:Hostname` + `PodAntiAff:Required:Hostname` | 2 | 1 | 0.14% | 0.11% | 2 |
| `PROFILE-55` | `PodAff:Required:Zone` + `PodAntiAff:Preferred:Hostname` | 2 | 2 | 0.14% | 0.11% | 2 |
| `PROFILE-56` | `PodAntiAff:Required:Hostname` + `Priority:Assign:custom-named` | 2 | 1 | 0.14% | 0.11% | 2 |

### PROFILE-01: PodAntiAff:Preferred:Hostname + PodAntiAff:Required:Hostname

- **Frequenza:** **14** repository (1.00% analizzate), 14 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-02: NodeAff:Required:ArchOrOS + PodAntiAff:Preferred:Hostname

- **Frequenza:** **12** repository (0.86% analizzate), 12 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-03: NodeAff:Required:ArchOrOS + Priority:Assign:system-node-critical

- **Frequenza:** **11** repository (0.79% analizzate), 11 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-04: NodeAff:Required:ControlPlaneOrRole + Priority:Assign:system-cluster-critical

- **Frequenza:** **10** repository (0.72% analizzate), 10 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-05: PodAntiAff:Required:Hostname + Priority:Assign:system-cluster-critical

- **Frequenza:** **10** repository (0.72% analizzate), 10 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-06: NodeAff:Required:CustomLabel + Priority:Assign:system-node-critical

- **Frequenza:** **9** repository (0.64% analizzate), 9 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-07: NodeAff:Required:NodePoolOrInstance + Priority:Assign:system-node-critical

- **Frequenza:** **9** repository (0.64% analizzate), 9 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-08: PodAntiAff:Preferred:Zone + PodAntiAff:Required:Hostname

- **Frequenza:** **9** repository (0.64% analizzate), 9 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-09: NodeAff:Preferred:CustomLabel + NodeAff:Required:CustomLabel

- **Frequenza:** **7** repository (0.50% analizzate), 7 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-10: NodeAff:Required:HardwareOrStorage + Priority:Assign:system-node-critical

- **Frequenza:** **7** repository (0.50% analizzate), 7 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-11: NodeAff:Required:CustomLabel + PodAntiAff:Preferred:Hostname

- **Frequenza:** **6** repository (0.43% analizzate), 6 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-12: PodAntiAff:Required:Hostname + Priority:Assign:system-cluster-critical + Priority:Assign:system-node-critical

- **Frequenza:** **6** repository (0.43% analizzate), 6 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-13: NodeAff:Preferred:ArchOrOS + NodeAff:Required:ArchOrOS

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-14: NodeAff:Preferred:CustomLabel + NodeAff:Required:ZoneOrRegion

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-15: NodeAff:Preferred:CustomLabel + PodAntiAff:Required:Hostname

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Combinazione multi-vincolo nello stesso template/manifest.
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-16: NodeAff:Required:ControlPlaneOrRole + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-17: PodAntiAff:Preferred:OtherOrUnspecified + PodAntiAff:Required:OtherOrUnspecified

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-18: PodAntiAff:Required:Hostname + Priority:Assign:system-node-critical

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-19: PodAntiAff:Required:Hostname + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **5** repository (0.36% analizzate), 5 file.
- **Sintesi interazione:** Modello HA a due livelli: esclusione stretta per nodo (podAntiAffinity required) + bilanciamento rigido tra zone (topologySpreadConstraints)
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-20: NodeAff:Required:ArchOrOS + Priority:Assign:custom-high

- **Frequenza:** **4** repository (0.29% analizzate), 4 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-21: NodeAff:Required:CustomLabel + PodAntiAff:Required:Hostname

- **Frequenza:** **4** repository (0.29% analizzate), 4 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-22: NodeAff:Required:Unspecified + PodAntiAff:Required:Hostname

- **Frequenza:** **4** repository (0.29% analizzate), 4 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-23: PodAntiAff:Preferred:Hostname + PodAntiAff:Required:Hostname + Priority:Assign:templated

- **Frequenza:** **4** repository (0.29% analizzate), 4 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-24: PodAntiAff:Required:Hostname + TSC:Soft:Zone:maxSkew=1

- **Frequenza:** **4** repository (0.29% analizzate), 4 file.
- **Sintesi interazione:** Combinazione multi-vincolo nello stesso template/manifest.
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali).
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-25: NodeAff:Required:ArchOrOS + Priority:Assign:unspecified

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-26: NodeAff:Required:ControlPlaneOrRole + PodAntiAff:Required:Hostname

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-27: NodeAff:Required:CustomLabel + Priority:Assign:custom-high

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-28: NodeAff:Required:NodePoolOrInstance + PodAntiAff:Required:Hostname + Priority:Assign:system-cluster-critical + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Modello HA a due livelli: esclusione stretta per nodo (podAntiAffinity required) + bilanciamento rigido tra zone (topologySpreadConstraints); Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-29: NodeAff:Required:ZoneOrRegion + PodAntiAff:Preferred:Hostname

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-30: PodAff:Required:Hostname + PodAntiAff:Preferred:Hostname

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-31: PodAntiAff:Required:Hostname + Priority:Assign:custom-high

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-32: PodAntiAff:Required:Hostname + Priority:Assign:templated

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-33: PodAntiAff:Required:Hostname + TSC:Hard:Hostname:maxSkew=1

- **Frequenza:** **3** repository (0.21% analizzate), 3 file.
- **Sintesi interazione:** Ridondanza difensiva: podAntiAffinity required + topologySpreadConstraints hard su hostname
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-34: NodeAff:Preferred:ControlPlaneOrRole + NodeAff:Required:ControlPlaneOrRole

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-35: NodeAff:Preferred:ControlPlaneOrRole + PodAntiAff:Required:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Combinazione multi-vincolo nello stesso template/manifest.
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-36: NodeAff:Required:ArchOrOS + PodAntiAff:Preferred:Zone

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-37: NodeAff:Required:ArchOrOS + PodAntiAff:Required:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-38: NodeAff:Required:ArchOrOS + Priority:Assign:custom-named

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-39: NodeAff:Required:ArchOrOS + Priority:Assign:templated

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-40: NodeAff:Required:ControlPlaneOrRole + PodAntiAff:Required:Hostname + Priority:Assign:system-cluster-critical + Priority:Assign:system-node-critical

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-41: NodeAff:Required:ControlPlaneOrRole + Priority:Assign:system-node-critical

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-42: NodeAff:Required:CustomLabel + NodeAff:Required:HardwareOrStorage

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-43: NodeAff:Required:CustomLabel + PodAff:Required:Hostname + PodAntiAff:Preferred:Hostname + PodAntiAff:Required:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-44: NodeAff:Required:CustomLabel + PodAff:Required:Hostname + PodAntiAff:Required:Hostname + Priority:Assign:custom-high

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-45: NodeAff:Required:CustomLabel + PodAntiAff:Required:Hostname + Priority:Assign:system-node-critical

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-46: NodeAff:Required:CustomLabel + Priority:Assign:custom-named

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-47: NodeAff:Required:CustomLabel + Priority:Assign:unspecified

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-48: NodeAff:Required:CustomLabel + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-49: NodeAff:Required:Unspecified + PodAntiAff:Preferred:OtherOrUnspecified

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity; Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-50: NodeAff:Required:Unspecified + Priority:Assign:templated

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria; Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-51: NodeAff:Required:Unspecified + TSC:Soft:Hostname:maxSkew=1

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-52: NodeAff:Required:ZoneOrRegion + PodAntiAff:Required:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-53: NodeAff:Required:ZoneOrRegion + TSC:Hard:Zone:maxSkew=1

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Restrizione del pool di nodi ammessi tramite nodeAffinity obbligatoria
- **Topologia consigliata:** Cluster con 3 zone (`topology.kubernetes.io/zone`) x 2 nodi per zona (6 nodi totali), pool di nodi etichettati + nodi esclusi dal selettore.
- **Condizione di stress:** guasto/cordon di una zona o scalabilità repliche > numero nodi idonei.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-54: PodAff:Required:Hostname + PodAntiAff:Required:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Combinazione multi-vincolo nello stesso template/manifest.
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-55: PodAff:Required:Zone + PodAntiAff:Preferred:Hostname

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Scoring preferenziale con podAntiAffinity
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### PROFILE-56: PodAntiAff:Required:Hostname + Priority:Assign:custom-named

- **Frequenza:** **2** repository (0.14% analizzate), 2 file.
- **Sintesi interazione:** Prioritizzazione/preemption tramite priorityClassName
- **Topologia consigliata:** Cluster con 3-4 nodi worker etichettati con `kubernetes.io/hostname`, PriorityClass definite + workload filler a bassa priorità.
- **Condizione di stress:** scalabilità repliche oltre la soglia nodi/skew o drenaggio di 1 nodo; saturazione risorse con pod a bassa priorità per testare preemption.
- **Interazione attesa:** Tutti i vincoli `required` / `DoNotSchedule` agiscono in AND logico nella fase di Filter; il fallimento di uno solo blocca il pod in Pending, mentre `ScheduleAnyway` / `preferred` agiscono nella fase di Score.

### Archetipi macro di co-occorrenza (varianti accorpate per tipo di vincolo)

| Archetipo multi-vincolo | Repo uniche | % analizzate | File |
|---|---:|---:|---:|
| `PodAntiAff:Preferred:Hostname` + `PodAntiAff:Required:Hostname` | 14 | 1.00% | 14 |
| `NodeAff:Required:ArchOrOS` + `PodAntiAff:Preferred:Hostname` | 12 | 0.86% | 12 |
| `NodeAff:Required:ArchOrOS` + `Priority:Assign:system-node-critical` | 11 | 0.79% | 11 |
| `NodeAff:Required:ControlPlaneOrRole` + `Priority:Assign:system-cluster-critical` | 10 | 0.72% | 10 |
| `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` | 10 | 0.72% | 10 |
| `NodeAff:Required:CustomLabel` + `Priority:Assign:system-node-critical` | 9 | 0.64% | 9 |
| `NodeAff:Required:NodePoolOrInstance` + `Priority:Assign:system-node-critical` | 9 | 0.64% | 9 |
| `PodAntiAff:Preferred:Zone` + `PodAntiAff:Required:Hostname` | 9 | 0.64% | 9 |
| `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:CustomLabel` | 7 | 0.50% | 7 |
| `NodeAff:Required:HardwareOrStorage` + `Priority:Assign:system-node-critical` | 7 | 0.50% | 7 |
| `NodeAff:Required:CustomLabel` + `PodAntiAff:Preferred:Hostname` | 6 | 0.43% | 6 |
| `PodAntiAff:Required:Hostname` + `Priority:Assign:system-cluster-critical` + `Priority:Assign:system-node-critical` | 6 | 0.43% | 6 |
| `NodeAff:Preferred:ArchOrOS` + `NodeAff:Required:ArchOrOS` | 5 | 0.36% | 5 |
| `NodeAff:Preferred:CustomLabel` + `NodeAff:Required:ZoneOrRegion` | 5 | 0.36% | 5 |
| `NodeAff:Preferred:CustomLabel` + `PodAntiAff:Required:Hostname` | 5 | 0.36% | 5 |

## 5. Pattern rari (< 2 repository) o non generalizzabili

| ID Canonico | Categoria | Generalizzabile | Repo uniche | Osservazioni |
|---|---|---|---:|---:|
| `Other:Unclassified` | Other | No (CRD/incompleto) | 9 | 11 |
| `Combined:MultiConstraintWrapper` | CombinedDeclaration | No (CRD/incompleto) | 9 | 10 |
| `Other:CRDSchemaOrHelmTemplate` | Other | No (CRD/incompleto) | 5 | 6 |
| `PodAntiAff:Preferred:HelmToggle` | PodAntiAffinity | Sì | 1 | 1 |
| `PodAntiAff:Required:HostnameAndZone` | PodAntiAffinity | Sì | 1 | 1 |
| `PodAntiAff:Required:Region` | PodAntiAffinity | Sì | 1 | 1 |

## 6. Limiti dell'analisi e avvertenze sperimentali

- **Analisi statica vs runtime:** la presenza di `topologySpreadConstraints`, `affinity` o `priorityClassName` in un manifest o in `values.yaml` di un chart Helm non dimostra che il vincolo sia attivo a runtime nel cluster.
- **Bias della query di raccolta:** se il dataset di partenza è stato estratto con una query mirata (es. `topologySpreadConstraints` + `DoNotSchedule`), le frequenze relative riflettono il campione filtrato e non l'intero ecosistema Kubernetes.
- **Esempi di documentazione e fixture:** i conteggi distinguono esplicitamente le repository con configurazioni concrete da quelle contenenti placeholder di documentazione (`antarctica-east1`, `another-node-label-key`) o template Helm non risolti.
