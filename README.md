# CHEW Copilot

A multilingual triage assistant for Nigerian Community Health Extension Workers (CHEWs).

A CHEW describes a sick child's symptoms in English, Pidgin, Yoruba, Igbo or Hausa. The copilot answers in the same language with a short summary, the questions still worth asking, and one referral decision: **refer now**, **monitor** or **home care**. Every decision cites the protocol section it is based on.

It covers children aged 2 months to 5 years and is grounded in WHO IMCI (Integrated Management of Childhood Illness) and Nigeria primary health care protocols.

> Decision support only, not a substitute for clinical judgment. It never diagnoses a disease and never names a drug or a dose.

## Example

```
CHEW:    Pikin get fever since morning
Copilot: Language: Pidgin
         Summary: Pikin get fever since morning.
         Still need to know: How high is the fever? Any cough, vomiting, or trouble drinking?
         Referral: MONITOR   (based on fever-002, gds-001)

CHEW:    E dey vomit too, no wan chop
Copilot: Referral: REFER NOW   (based on gds-001: vomiting is a general danger sign)
```

More cases, with the expected outcome for each, are in [`demo_cases.md`](demo_cases.md).

## How it works

1. **Detect the language** on the first message. `langdetect` catches English (with a check for Pidgin markers); a few-shot LLM classifier separates Pidgin, Yoruba, Igbo and Hausa (`agent/language_id.py`).
2. **Translate for search.** The message is turned into English medical keywords, with a dictionary fallback for common terms (`agent/translate.py`).
3. **Retrieve the protocol.** The keywords are embedded with `all-MiniLM-L6-v2` and matched by cosine similarity against chunks of the IMCI corpus (`rag/`).
4. **Decide, under hard rules.** The retrieved sections, the conversation so far and the target language go to the model with a safety-first system prompt: no diagnosis, no medication, cite every recommendation, follow the protocol's classification when it is clear (`agent/system_prompt.py`).
5. **Check the answer.** The reply must be JSON with a summary, follow-up questions, exactly one of the three referral flags and its source, or it is rejected (`agent/core.py`).
6. **Remember the case.** Each chat keeps its own session, so a later message ("e dey vomit too") can change the decision (`agent/session.py`).

The chat interface is Gradio (`app.py`). The model is served through the BTL API (`agent/btl_client.py`).

## Run it

```bash
pip install -r requirements.txt
cp .env.example .env        # add your BTL_API_KEY
python app.py
```

To rebuild the protocol index from PDFs placed in `data/raw/`:

```bash
python data/prepare_corpus.py
python rag/embed.py
```

## Tests

```bash
pytest tests/ -v
```

The connection and turn-handling checks call the live API, so they need `BTL_API_KEY` set.

## Project layout

```
agent/   language detection, translation, prompt, triage call, sessions
rag/     embedding and retrieval over the protocol corpus
data/    corpus preparation and the processed IMCI chunks
app.py   Gradio chat interface
```

## License

Code is MIT licensed. The protocol text in `data/` comes from WHO IMCI and Nigerian PHC materials and stays under their own terms.
