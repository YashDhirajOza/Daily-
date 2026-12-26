# Daily code: AI agents, Go services and computer science notes

What I learn, one file at a time. Some of it is polished, some of it is a question I had at midnight.

## Best places to start

| Project | What it is |
|---|---|
| [`url-shortener/`](url-shortener) | A URL shortener in Go with Gin, PostgreSQL and Redis, split into handlers, services and middleware |
| [`firewall/`](firewall) | A TCP gate in Go that lets you in with a one-time QR code (SHA-256). A sketch, and not real security |
| [`Https-Simple-Server/`](Https-Simple-Server) | The same web server before and after goroutines |
| [`Email-verifier/`](Email-verifier) | Checks an email address in three steps: syntax, domain, mail server |
| [`Vector-Searching/`](Vector-Searching) | Store and search embeddings in Qdrant, from Go and Python |

## By topic

- **AI agents and chains (LangChain):** [`first_agent.py`](first_agent.py), [`second_agent.py`](second_agent.py), [`third_agent.py`](third_agent.py), [`parallel_chain.py`](parallel_chain.py), [`conditional_chain_agent.py`](conditional_chain_agent.py), [`SIMPLE_QA_pdf.py`](SIMPLE_QA_pdf.py)
- **Machine learning:** decision trees and logistic regression in notebooks, and hand tracking in [`handcontorl-v1.ipynb`](handcontorl-v1.ipynb)
- **Speech:** Hindi text to speech in [`wokring_1_hindi_tts.ipynb`](wokring_1_hindi_tts.ipynb)
- **Concurrency:** the dining philosophers in [Go](Philosopher.go) and [Java](Philosopher.java)
- **Same exercise, three languages:** the `Q` folders, in Go, Java and Lua
- **Notes:** [operating systems](OS-1.md), and [computer networks](Computer_Network)

## Good to know

The AI scripts need your own key in a `.env` file. Files are kept as I wrote them, so a few early ones do not run. The language model file `all-minilm-l6-v2-q8_0.gguf` is [all-MiniLM-L6-v2](https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2), Apache 2.0 licensed. The PDF files belong to their authors.

---

By [Yash Oza](https://yash-oza.vercel.app), data science student in Ahmedabad. More: [projects](https://yash-oza.vercel.app/projects/) · [GitHub](https://github.com/YashDhirajOza)
