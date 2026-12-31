from src.chatbot import FAQChatbot


def test_greeting():
    bot = FAQChatbot()
    res = bot.get_response("hello")
    assert res["score"] == 1.0
    assert "Hello" in res["answer"]


def test_empty_query():
    bot = FAQChatbot()
    res = bot.get_response("   ")
    assert res["matched_question"] is None
    assert res["score"] == 0.0


def test_refund_match():
    bot = FAQChatbot()
    res = bot.get_response("How long does a refund take?", threshold=0.2)
    assert res["matched_question"] == "How long does a refund take?"


def test_category_filter():
    bot = FAQChatbot()
    res = bot.get_response("reset password", category="Account", threshold=0.15)
    assert res["category"] == "Account"