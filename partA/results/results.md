Corpus: corpus (1012 parallel sentences per language)

### Raw rates (tokens per unit)

| tokenizer | lang | tok/word | tok/grapheme | tok/byte | tok/sentence |
|---|---|---|---|---|---|
| gpt2 | eng | 1.235 | 0.205 | 0.205 | 26.7 |
| gpt2 | ben | 13.313 | 3.184 | 0.745 | 256.6 |
| gpt2 | hin | 7.826 | 2.335 | 0.595 | 198.3 |
| gpt2 | kan | 22.794 | 4.078 | 0.979 | 362.6 |
| gpt2 | mal | 27.456 | 5.166 | 0.996 | 405.1 |
| gpt2 | mar | 11.151 | 2.648 | 0.598 | 209.9 |
| gpt2 | tam | 25.041 | 4.217 | 0.997 | 415.1 |
| gpt2 | tel | 20.694 | 4.592 | 0.992 | 346.4 |
| llama3 | eng | 1.241 | 0.206 | 0.206 | 26.8 |
| llama3 | ben | 8.133 | 1.945 | 0.455 | 156.8 |
| llama3 | hin | 2.671 | 0.797 | 0.203 | 67.7 |
| llama3 | kan | 14.925 | 2.670 | 0.641 | 237.4 |
| llama3 | mal | 16.256 | 3.059 | 0.590 | 239.8 |
| llama3 | mar | 3.987 | 0.947 | 0.214 | 75.0 |
| llama3 | tam | 12.381 | 2.085 | 0.493 | 205.2 |
| llama3 | tel | 13.285 | 2.948 | 0.637 | 222.4 |
| gemma | eng | 1.234 | 0.205 | 0.205 | 26.7 |
| gemma | ben | 3.696 | 0.884 | 0.207 | 71.2 |
| gemma | hin | 1.962 | 0.585 | 0.149 | 49.7 |
| gemma | kan | 5.531 | 0.990 | 0.237 | 88.0 |
| gemma | mal | 5.871 | 1.105 | 0.213 | 86.6 |
| gemma | mar | 3.197 | 0.759 | 0.171 | 60.2 |
| gemma | tam | 4.182 | 0.704 | 0.166 | 69.3 |
| gemma | tel | 4.562 | 1.012 | 0.219 | 76.4 |
| hf:google/muril-base-cased | eng | 1.259 | 0.209 | 0.209 | 27.3 |
| hf:google/muril-base-cased | ben | 1.416 | 0.339 | 0.079 | 27.3 |
| hf:google/muril-base-cased | hin | 1.245 | 0.371 | 0.095 | 31.5 |
| hf:google/muril-base-cased | kan | 1.825 | 0.327 | 0.078 | 29.0 |
| hf:google/muril-base-cased | mal | 2.188 | 0.412 | 0.079 | 32.3 |
| hf:google/muril-base-cased | mar | 1.540 | 0.366 | 0.083 | 29.0 |
| hf:google/muril-base-cased | tam | 1.741 | 0.293 | 0.069 | 28.9 |
| hf:google/muril-base-cased | tel | 1.960 | 0.435 | 0.094 | 32.8 |

### Premium vs English implied by each denominator (1.00 = same cost as English)

| tokenizer | lang | per word | per grapheme | per byte | **per parallel sentence** [95% CI] |
|---|---|---|---|---|---|
| gpt2 | ben | 10.78 | 15.54 | 3.64 | **9.60** [9.49, 9.71] |
| gpt2 | hin | 6.34 | 11.39 | 2.90 | **7.42** [7.33, 7.51] |
| gpt2 | kan | 18.46 | 19.90 | 4.78 | **13.57** [13.41, 13.73] |
| gpt2 | mal | 22.23 | 25.21 | 4.86 | **15.16** [14.98, 15.34] |
| gpt2 | mar | 9.03 | 12.92 | 2.92 | **7.85** [7.76, 7.95] |
| gpt2 | tam | 20.28 | 20.57 | 4.87 | **15.53** [15.34, 15.71] |
| gpt2 | tel | 16.76 | 22.41 | 4.84 | **12.96** [12.79, 13.12] |
| llama3 | ben | 6.55 | 9.45 | 2.21 | **5.84** [5.77, 5.90] |
| llama3 | hin | 2.15 | 3.87 | 0.99 | **2.52** [2.49, 2.55] |
| llama3 | kan | 12.03 | 12.97 | 3.12 | **8.84** [8.73, 8.95] |
| llama3 | mal | 13.10 | 14.86 | 2.87 | **8.93** [8.83, 9.04] |
| llama3 | mar | 3.21 | 4.60 | 1.04 | **2.79** [2.77, 2.82] |
| llama3 | tam | 9.98 | 10.12 | 2.40 | **7.64** [7.55, 7.73] |
| llama3 | tel | 10.71 | 14.32 | 3.10 | **8.28** [8.18, 8.39] |
| gemma | ben | 2.99 | 4.31 | 1.01 | **2.67** [2.64, 2.69] |
| gemma | hin | 1.59 | 2.86 | 0.73 | **1.86** [1.84, 1.88] |
| gemma | kan | 4.48 | 4.83 | 1.16 | **3.29** [3.26, 3.33] |
| gemma | mal | 4.76 | 5.39 | 1.04 | **3.24** [3.21, 3.28] |
| gemma | mar | 2.59 | 3.71 | 0.84 | **2.25** [2.23, 2.28] |
| gemma | tam | 3.39 | 3.44 | 0.81 | **2.60** [2.57, 2.62] |
| gemma | tel | 3.69 | 4.94 | 1.07 | **2.86** [2.82, 2.89] |
| hf:google/muril-base-cased | ben | 1.12 | 1.62 | 0.38 | **1.00** [0.99, 1.01] |
| hf:google/muril-base-cased | hin | 0.99 | 1.78 | 0.45 | **1.16** [1.15, 1.17] |
| hf:google/muril-base-cased | kan | 1.45 | 1.56 | 0.38 | **1.06** [1.05, 1.08] |
| hf:google/muril-base-cased | mal | 1.74 | 1.97 | 0.38 | **1.18** [1.17, 1.20] |
| hf:google/muril-base-cased | mar | 1.22 | 1.75 | 0.40 | **1.06** [1.05, 1.07] |
| hf:google/muril-base-cased | tam | 1.38 | 1.40 | 0.33 | **1.06** [1.05, 1.07] |
| hf:google/muril-base-cased | tel | 1.56 | 2.08 | 0.45 | **1.20** [1.19, 1.22] |
