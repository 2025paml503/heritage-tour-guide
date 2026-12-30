# HeritageGuide Tour Bot — Architecture (D6)

Pipeline style: **cascaded** — every stage is inspectable and can be repaired before the next stage runs.

Editable source (Mermaid). Open in <https://mermaid.live> or import into draw.io, or run
`python scripts/draw_architecture.py` to render the matplotlib version (`diagram/architecture.png`).

```mermaid
flowchart LR
  IN["User input<br/>audio · image · text"]

  subgraph HEAR["hear.py"]
    VAD["Silero VAD<br/>2 MB"] --> ASR["Whisper-small 244 M<br/>language detected HERE"]
  end
  RAIL["guard.py: input_rail<br/>regex + small-LLM judge"]
  subgraph SEE["see.py"]
    CLIP["CLIP ViT-B/32 151 M<br/>triage + retrieval"] --> VLM["Qwen2.5-VL-3B<br/>describe JSON"]
  end
  subgraph ACT["agent.py — ReAct loop (<=5 steps)"]
    LLM["Llama-3.2-3B (Ollama)"] --> TOOLS["tools.py<br/>4 Pydantic functions"]
  end
  GROUND["turn.py: GROUND<br/>evidence ids"]
  OUTCHK["guard.py: output_ok<br/>drop ungrounded numbers"]
  subgraph SPK["speak.py"]
    TTS["MMS-TTS 36 M x2<br/>speech produced HERE"]
  end
  OUT["Reply: speech + screen points"]

  IN -- "audio" --> HEAR
  HEAR -- "transcript + confidence" --> RAIL
  RAIL -- "text" --> SEE
  IN -- "image" --> SEE
  SEE -- "CLIP match / VLM JSON" --> ACT
  ACT -- "tool call / tool result" --> GROUND
  GROUND -- "evidence ids" --> OUTCHK
  OUTCHK -- "grounded speech" --> SPK
  SPK -- "speech" --> OUT

  HEAR -. "R1: ASR conf < 0.60 → confirm / buttons" .-> IN
  SEE -. "R2: blur < 60 or brightness < 45 → retake" .-> IN
  SEE -. "R3: CLIP sim < 0.80 or margin < 0.03 → ask" .-> IN

  PII["guard.py PII redaction — 3 points<br/>(1) transcript  (2) VLM/tool output  (3) log"]:::guard
  CFG["config.py thresholds"]:::cfg
  DATA["data.py MON / PLACES"]:::cfg
  RAIL -.-> CFG
  ACT -.-> DATA
  GROUND -.-> PII

  classDef guard fill:#fee2e2,stroke:#b91c1c;
  classDef cfg fill:#f1f5f9,stroke:#64748b;
```
