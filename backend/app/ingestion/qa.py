_pipeline = None


def get_qa_pipeline():
    global _pipeline
    if _pipeline is None:
        from transformers import pipeline
        _pipeline = pipeline(
            "question-answering",
            model="cmarkea/distilcamembert-base-qa",
            tokenizer="cmarkea/distilcamembert-base-qa",
            device=-1,
        )
    return _pipeline