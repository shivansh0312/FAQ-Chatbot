import time
from src.chatbot import FAQChatbot

TEST_CASES = [
    ("reset my password", "How do I reset my password?"),
    ("refund kab aayega", "How long does a refund take?"),
    ("cash on delivery available?", "Do you offer Cash on Delivery (COD)?"),
    ("delivery address change", "Can I change my delivery address?"),
    ("coupon code not working", "Why is my coupon code not working?"),
    ("gst bill chahiye", "Are GST invoices available for business buyers?"),
]

bot = FAQChatbot()
correct = 0
latencies = []

for query, expected_q in TEST_CASES:
    start = time.perf_counter()
    res = bot.get_response(query, threshold=0.25)
    latencies.append((time.perf_counter() - start) * 1000)

    matched = res["matched_question"]
    is_ok = matched == expected_q
    correct += int(is_ok)
    print(f"[{'PASS' if is_ok else 'FAIL'}] '{query}' -> {matched} (score={res['score']})")

print(f"\nAccuracy: {correct}/{len(TEST_CASES)} ({correct/len(TEST_CASES)*100:.1f}%)")
print(f"Avg Latency: {sum(latencies)/len(latencies):.2f} ms")