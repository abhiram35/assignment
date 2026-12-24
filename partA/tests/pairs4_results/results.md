Corpus: tests/pairs4 (4 parallel sentences per language)

### Raw rates (tokens per unit)

| tokenizer | lang | tok/word | tok/grapheme | tok/byte | tok/sentence |
|---|---|---|---|---|---|
| gpt2 | eng | 1.269 | 0.223 | 0.223 | 8.2 |
| gpt2 | hin | 8.083 | 2.587 | 0.612 | 48.5 |
| llama3 | eng | 1.231 | 0.216 | 0.216 | 8.0 |
| llama3 | hin | 2.542 | 0.813 | 0.192 | 15.2 |
| gemma | eng | 1.192 | 0.209 | 0.209 | 7.8 |
| gemma | hin | 2.083 | 0.667 | 0.158 | 12.5 |

### Premium vs English implied by each denominator (1.00 = same cost as English)

| tokenizer | lang | per word | per grapheme | per byte | **per parallel sentence** [95% CI] |
|---|---|---|---|---|---|
| gpt2 | hin | 6.37 | 11.60 | 2.75 | **5.88** [5.08, 6.91] |
| llama3 | hin | 2.06 | 3.76 | 0.89 | **1.91** [1.67, 2.22] |
| gemma | hin | 1.75 | 3.18 | 0.75 | **1.61** [1.53, 1.71] |
