"""
PRACTICAL 3
Aim : Creating a chatbot using advanced techniques like Transformer models.

Model : microsoft/DialoGPT-small  - a GPT-2 style Transformer that was fine-tuned
        on multi-turn conversations, so it actually replies like a chat partner.
        (Plain "gpt2" - used in the journal - only continues the user's sentence,
        which is why its answers repeated the input and rambled.)

Improvements over the journal code:
  * keeps conversation history (multi-turn context, last few turns)
  * passes an attention_mask and a proper pad token (removes the warning)
  * uses max_new_tokens + sampling (top-k / top-p / temperature) and
    no_repeat_ngram_size to avoid the repeated-sentence loops
  * decodes ONLY the newly generated tokens (does not echo the user's text)
  * commands:  'reset' clears memory,  'exit' / 'quit' / 'bye' ends the chat

Install : pip install torch transformers
Run     : python Practical_3_Transformer_Chatbot.py                 (interactive)
          python Practical_3_Transformer_Chatbot.py --demo          (scripted demo)
          python Practical_3_Transformer_Chatbot.py --model microsoft/DialoGPT-medium

Resource: the pre-trained model (~350 MB for DialoGPT-small) is downloaded
          automatically from Hugging Face on the first run and cached; later runs
          work offline.
"""
import argparse
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

EXIT_WORDS = {"exit", "quit", "bye", "goodbye"}


class TransformerChatbot:
    def __init__(self, model_name="microsoft/DialoGPT-small", max_history_turns=4):
        print(f"Loading model '{model_name}' ... (first run downloads it)")
        self.tokenizer = AutoTokenizer.from_pretrained(model_name)
        self.model = AutoModelForCausalLM.from_pretrained(model_name)
        self.model.eval()
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        self.eos = self.tokenizer.eos_token
        self.max_history_turns = max_history_turns
        self.history = []                      # list of (speaker, text)
        torch.manual_seed(42)

    def reset(self):
        self.history = []

    def _build_input(self, user_text):
        """DialoGPT format: every utterance ends with the EOS token."""
        self.history.append(("user", user_text))
        recent = self.history[-(2 * self.max_history_turns - 1):]
        prompt = "".join(text + self.eos for _, text in recent)
        enc = self.tokenizer(prompt, return_tensors="pt")
        # keep the context inside the model's window (leave room for the reply)
        limit = self.model.config.max_position_embeddings - 64
        if enc["input_ids"].shape[1] > limit:
            enc = {k: v[:, -limit:] for k, v in enc.items()}
        return enc

    @torch.no_grad()
    def reply(self, user_text, max_new_tokens=60):
        enc = self._build_input(user_text)
        output = self.model.generate(
            input_ids=enc["input_ids"],
            attention_mask=enc["attention_mask"],
            max_new_tokens=max_new_tokens,
            do_sample=True,
            top_k=50,
            top_p=0.92,
            temperature=0.75,
            no_repeat_ngram_size=3,
            pad_token_id=self.tokenizer.eos_token_id,
            eos_token_id=self.tokenizer.eos_token_id,
        )
        new_tokens = output[0, enc["input_ids"].shape[1]:]
        answer = self.tokenizer.decode(new_tokens, skip_special_tokens=True).strip()
        if not answer:
            answer = "Sorry, I didn't get that. Could you say it another way?"
        self.history.append(("bot", answer))
        return answer


def run_demo(bot):
    script = ["Hello! How are you today?",
              "Can you recommend a good movie?",
              "Why do you like it?",
              "What do you do in your free time?",
              "bye"]
    print("Chatbot: Hi there! How can I help you? (demo mode)")
    for line in script:
        print(f"You: {line}")
        if line.lower() in EXIT_WORDS:
            print("Chatbot: Goodbye! Have a nice day.")
            break
        print("Chatbot:", bot.reply(line))


def run_interactive(bot):
    print("Chatbot: Hi there! How can I help you?  (type 'reset' or 'exit')")
    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nChatbot: Goodbye!")
            break
        if not user_input:
            continue
        if user_input.lower() in EXIT_WORDS:
            print("Chatbot: Goodbye! Have a nice day.")
            break
        if user_input.lower() == "reset":
            bot.reset()
            print("Chatbot: Memory cleared. Let's start again!")
            continue
        print("Chatbot:", bot.reply(user_input))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--model", default="microsoft/DialoGPT-small")
    parser.add_argument("--demo", action="store_true", help="run a scripted conversation")
    args = parser.parse_args()

    bot = TransformerChatbot(args.model)
    if args.demo:
        run_demo(bot)
    else:
        run_interactive(bot)


if __name__ == "__main__":
    main()
