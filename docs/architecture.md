# Architecture

The MVP uses a two-way validation loop:

1. User uploads data.
2. Backend extracts text and chunks it.
3. TF-IDF retrieval finds relevant chunks.
4. Agent proposes its interpretation and asks for confirmation.
5. User confirms or corrects.
6. Agent answers using retrieved evidence and asks the next validation question.

For a production version, replace TF-IDF with embeddings + vector database and add authentication, audit logs, source-level access control, and human approval for high-risk operational recommendations.
