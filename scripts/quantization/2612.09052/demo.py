#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
复现论文 2612.09052《Dhīr: Sovereign Compact Foundation Models Pretrained from
Scratch on TPUs》中与模型压缩相关的核心结论：

  论文相关结论：Dhīr 2B（dense，2.03B 参数）以 BF16 训练并发布，
  量化到 4-bit（GGUF Q4_K_M）后为 1.29 GB 文件，在 7 个基准上
  仅比 BF16 差约 1.5 分。

本脚本（等价效果类复现，非论文模型本身——Dhīr 权重虽以 Apache 2.0 发布，
但 2B/5B 全量下载与多基准评测超出本机算力，故采用同量级 small LM 做
方法学复现）：
  1. 目标模型：Qwen3-0.6B（本机已缓存）；
  2. 复现 Q4_K_M 风格的 weight-only 量化：group=128 非对称 INT4
     （每 group 一个 scale 与一个 zero-point），W8 为同结构 INT8；
  3. 对照 BF16 原始权重，评测：
     (a) 40 句固定文本的困惑度（PPL）；
     (b) 40 道手工常识/知识选择题（四选一，字母匹配判分）；
     (c) 量化后磁盘占用估算（参数×bit + 每 group 元数据）。
  4. 结论与论文的「4-bit ≈ BF16 − 约 1.5 分」对照。

环境与限制：CPU 推理；fake-quant（量化→反量化后前向），数值效果与
真实 4-bit kernel 一致（权重被约束在 4-bit 网格上）。
"""
import time, json, re
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer

MODEL_ID = "Qwen/Qwen3-0.6B"
GROUP = 128
LETTERS = ["A", "B", "C", "D"]

PPL_TEXTS = [
    "The history of artificial intelligence began in antiquity, with myths, stories and rumors of artificial beings endowed with intelligence or consciousness by master craftsmen.",
    "Machine learning is a field of study in artificial intelligence concerned with the development of statistical algorithms that can learn from data and generalize to unseen data.",
    "The transformer architecture, introduced in 2017, relies entirely on an attention mechanism to draw global dependencies between input and output.",
    "Quantization reduces the number of bits that represent a number, shrinking memory footprints and speeding up inference on commodity hardware.",
    "India is a country in South Asia and the most populous democracy in the world, with a population of over 1.4 billion people.",
    "Photosynthesis is a process used by plants and other organisms to convert light energy into chemical energy that can later be released to fuel the organism's activities.",
    "The French Revolution was a period of radical political and societal change in France that began with the Estates General of 1789.",
    "Water is an inorganic compound with the chemical formula H2O, consisting of two hydrogen atoms and one oxygen atom.",
    "The Theory of Relativity, developed by Albert Einstein, describes gravity as a geometric property of space and time.",
    "A hash table is a data structure that implements an associative array, a structure that can map keys to values using a hash function.",
    "Python is a high-level, general-purpose programming language whose design philosophy emphasizes code readability with significant indentation.",
    "The mitochondrion is a double-membrane-bound organelle found in most eukaryotic organisms, generating most of the chemical energy needed to power the cell.",
    "Supply and demand is an economic model of price determination in a market, postulating that the unit price of a good will vary until it settles at a point of equilibrium.",
    "The Great Wall of China is a series of fortifications built across the historical northern borders of ancient Chinese states to protect against nomadic raids.",
    "Photosynthetic organisms such as plants, algae and cyanobacteria convert carbon dioxide and water into sugars and release oxygen as a byproduct.",
    "An operating system is system software that manages computer hardware and software resources, providing common services for computer programs.",
    "The periodic table is a tabular display of the chemical elements, organized by their atomic number, electron configuration and recurring chemical properties.",
    "Evolution by natural selection is the process by which populations of organisms change over generations through variation, inheritance and differential survival.",
    "The speed of light in vacuum is a universal physical constant equal to exactly 299792458 metres per second.",
    "Democracy is a form of government in which power is vested in the people, who rule directly or through freely elected representatives.",
    "Cellular respiration is a set of metabolic reactions that take place in the cells of organisms to convert chemical energy from nutrients into adenosine triphosphate.",
    "The printing press, invented by Johannes Gutenberg in the mid-15th century, revolutionized the spread of written information in Europe.",
    "Statistics is the discipline that concerns the collection, organization, analysis, interpretation and presentation of data.",
    "The Amazon rainforest, covering much of the Amazon basin, is the world's largest tropical rainforest and a major repository of biodiversity.",
    "Newton's laws of motion are three basic laws of classical mechanics that describe the relationship between the motion of an object and the forces acting on it.",
    "The immune system is a network of biological processes that protects an organism from diseases by detecting and responding to pathogens.",
    "Electricity is the set of physical phenomena associated with the presence and motion of matter possessing an electric charge.",
    "The Silk Road was a network of trade routes connecting the East and West, named after the lucrative silk trade carried out along its length.",
    "Genetics is the study of genes, genetic variation and heredity in organisms, and underlies much of modern biology and medicine.",
    "Inflation is a general increase in the prices of goods and services in an economy over a period of time, reducing purchasing power.",
    "The violin is a wooden string instrument, usually with four strings tuned in perfect fifths, played with a bow.",
    "Plate tectonics is the scientific theory that Earth's outer shell is divided into several plates that glide over the mantle.",
    "Vitamin C, also known as ascorbic acid, is a vitamin found in various foods and sold as a dietary supplement to prevent and treat scurvy.",
    "The United Nations is an intergovernmental organization founded in 1945 to maintain international peace and security and promote human rights.",
    "A black hole is a region of spacetime where gravity is so strong that nothing, not even light, can escape from it once past the event horizon.",
    "The industrial revolution was the transition to new manufacturing processes in Europe and the United States between 1760 and 1840.",
    "Hormones are signaling molecules produced by glands and transported by the circulatory system to regulate physiology and behavior.",
    "The game of Go originated in China more than 2500 years ago and is one of the oldest board games continuously played today.",
    "Renewable energy is energy derived from natural sources that are replenished at a higher rate than they are consumed, such as sunlight and wind.",
    "The human brain is the central organ of the human nervous system, containing about 86 billion neurons connected by synapses.",
]

QA = [
    ("What is the chemical symbol for gold?", ["Au", "Ag", "Gd", "Go"], 0),
    ("Which planet is known as the Red Planet?", ["Venus", "Mars", "Jupiter", "Mercury"], 1),
    ("What is the largest ocean on Earth?", ["Atlantic", "Indian", "Arctic", "Pacific"], 3),
    ("Who wrote the play Romeo and Juliet?", ["Charles Dickens", "William Shakespeare", "Jane Austen", "Mark Twain"], 1),
    ("What is the capital city of Japan?", ["Seoul", "Bangkok", "Tokyo", "Beijing"], 2),
    ("How many sides does a hexagon have?", ["Five", "Six", "Seven", "Eight"], 1),
    ("What is the smallest unit of life?", ["Atom", "Cell", "Molecule", "Organ"], 1),
    ("Which gas makes up most of Earth's atmosphere?", ["Oxygen", "Carbon dioxide", "Nitrogen", "Hydrogen"], 2),
    ("What year did World War II end?", ["1943", "1944", "1945", "1946"], 2),
    ("Which language is primarily spoken in Brazil?", ["Spanish", "Portuguese", "French", "Italian"], 1),
    ("What is the powerhouse of the cell?", ["Nucleus", "Ribosome", "Mitochondria", "Golgi apparatus"], 2),
    ("Which element has atomic number 1?", ["Helium", "Oxygen", "Carbon", "Hydrogen"], 3),
    ("What is the currency of the United Kingdom?", ["Euro", "Dollar", "Pound sterling", "Yen"], 2),
    ("Which scientist proposed the law of universal gravitation?", ["Isaac Newton", "Albert Einstein", "Galileo Galilei", "Niels Bohr"], 0),
    ("What is the longest river in the world?", ["Amazon", "Nile", "Yangtze", "Mississippi"], 1),
    ("How many continents are there on Earth?", ["Five", "Six", "Seven", "Eight"], 2),
    ("What is the boiling point of water at sea level in Celsius?", ["90", "95", "100", "110"], 2),
    ("Which organ pumps blood through the human body?", ["Liver", "Lung", "Heart", "Kidney"], 2),
    ("What is the largest desert in the world?", ["Sahara", "Gobi", "Antarctic Desert", "Arabian Desert"], 2),
    ("Which country hosted the 2016 Summer Olympics?", ["China", "Brazil", "UK", "Russia"], 1),
    ("What does DNA primarily store?", ["Genetic information", "Electrical charge", "Oxygen", "Fat"], 0),
    ("Which instrument has 88 keys in its standard form?", ["Guitar", "Violin", "Piano", "Flute"], 2),
    ("What is the square root of 144?", ["10", "11", "12", "14"], 2),
    ("Which gas do plants absorb for photosynthesis?", ["Oxygen", "Nitrogen", "Carbon dioxide", "Methane"], 2),
    ("Who painted the Mona Lisa?", ["Vincent van Gogh", "Leonardo da Vinci", "Pablo Picasso", "Claude Monet"], 1),
    ("What is the hardest natural material?", ["Gold", "Iron", "Diamond", "Quartz"], 2),
    ("Which planet is closest to the Sun?", ["Mercury", "Venus", "Earth", "Mars"], 0),
    ("What is the official language of Germany?", ["English", "German", "Dutch", "French"], 1),
    ("How many minutes are in an hour?", ["30", "50", "60", "90"], 2),
    ("Which animal is known for having a long trunk?", ["Giraffe", "Elephant", "Kangaroo", "Hippopotamus"], 1),
    ("What is the study of stars and planets called?", ["Geology", "Astronomy", "Biology", "Chemistry"], 1),
    ("Which vitamin is produced when skin is exposed to sunlight?", ["Vitamin A", "Vitamin B12", "Vitamin C", "Vitamin D"], 3),
    ("What is the main ingredient in guacamole?", ["Tomato", "Avocado", "Onion", "Pepper"], 1),
    ("Which sea creature has eight arms?", ["Squid", "Octopus", "Starfish", "Jellyfish"], 1),
    ("What is the tallest mountain above sea level?", ["K2", "Mount Everest", "Kangchenjunga", "Makalu"], 1),
    ("Which sport is played at Wimbledon?", ["Tennis", "Golf", "Cricket", "Rugby"], 0),
    ("What is the freezing point of water in Fahrenheit?", ["32", "0", "100", "212"], 0),
    ("Which metal is liquid at room temperature?", ["Iron", "Aluminum", "Mercury", "Copper"], 2),
    ("How many colors are in a rainbow?", ["Five", "Six", "Seven", "Nine"], 2),
    ("What is the capital of Australia?", ["Sydney", "Melbourne", "Canberra", "Perth"], 2),
]


def fake_quant_weight(w, bits, group=GROUP):
    out, inn = w.shape
    pad = (group - inn % group) % group
    g = torch.nn.functional.pad(w.detach().float(), (0, pad)).reshape(out, -1, group)
    qmax = 2 ** bits - 1
    mn, mx = g.min(-1, keepdim=True).values, g.max(-1, keepdim=True).values
    scale = (mx - mn).clamp(min=1e-8) / qmax
    zero = torch.round(-mn / scale).clamp(0, qmax)
    q = torch.round(g / scale + zero).clamp(0, qmax)
    return ((q - zero) * scale).reshape(out, -1)[:, :inn].to(w.dtype)


def set_precision(model, bits):
    for _, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            if not hasattr(mod, "_orig_weight"):
                mod._orig_weight = mod.weight.data.clone()
            mod.weight.data = (mod._orig_weight.clone() if bits is None
                               else fake_quant_weight(mod._orig_weight, bits))


def est_size_bytes(model, bits, group=GROUP):
    total, meta = 0, 0
    for _, mod in model.named_modules():
        if isinstance(mod, torch.nn.Linear):
            o, i = mod.weight.shape
            total += o * i * bits / 8
            meta += o * (i // group + (1 if i % group else 0)) * 6  # fp16 scale + int8-ish zero
    return total + meta


@torch.no_grad()
def perplexity(model, tok, texts):
    nll, ntok = 0.0, 0
    for t in texts:
        ids = tok(t, return_tensors="pt").input_ids
        logits = model(ids, labels=ids).loss
        nll += logits.item() * ids.shape[1]
        ntok += ids.shape[1]
    return 2.718281828 ** (nll / ntok)


@torch.no_grad()
def qa_accuracy(model, tok):
    correct = 0
    for q, ch, ans in QA:
        body = "Answer the following multiple choice question with a single letter.\n\nQuestion: " + q + "\n" + \
               "\n".join(f"{LETTERS[i]}. {c}" for i, c in enumerate(ch)) + "\nAnswer:"
        ids = tok(body, return_tensors="pt")
        out = model.generate(**ids, max_new_tokens=6, do_sample=False, pad_token_id=tok.eos_token_id)
        text = tok.decode(out[0][ids["input_ids"].shape[1]:], skip_special_tokens=True)
        m = re.search(r"\b([ABCD])\b", text)
        if m and m.group(1) == LETTERS[ans]:
            correct += 1
    return correct, len(QA)


def main():
    tok = AutoTokenizer.from_pretrained(MODEL_ID)
    model = AutoModelForCausalLM.from_pretrained(MODEL_ID, torch_dtype=torch.float32).eval()

    fp32_bytes = sum(p.numel() * 4 for p in model.parameters())
    res = {"model": MODEL_ID, "note": "Q4_K_M-style weight-only group-128 asymmetric INT4 (RTN fake-quant)",
           "fp32_param_bytes": fp32_bytes}
    print(f"FP32 param bytes: {fp32_bytes/1e9:.2f} GB", flush=True)

    for label, bits in [("BF16", None), ("W4", 4), ("W8", 8)]:
        t0 = time.time()
        set_precision(model, bits)
        ppl = perplexity(model, tok, PPL_TEXTS)
        c, n = qa_accuracy(model, tok)
        size = fp32_bytes if bits is None else est_size_bytes(model, bits)
        res[label] = {"ppl": round(ppl, 3), "qa": f"{c}/{n}",
                      "est_weight_bytes": int(size),
                      "time_s": round(time.time() - t0)}
        print(f"[{label}] PPL={ppl:.2f} QA={c}/{n} est_size={size/1e9:.3f} GB "
              f"({time.time()-t0:.0f}s)", flush=True)

    b = res["BF16"]
    res["W4_vs_BF16"] = {"ppl_delta": round(res["W4"]["ppl"] - b["ppl"], 3),
                         "size_ratio": round(res["W4"]["est_weight_bytes"] / fp32_bytes, 3)}
    res["W8_vs_BF16"] = {"ppl_delta": round(res["W8"]["ppl"] - b["ppl"], 3),
                         "size_ratio": round(res["W8"]["est_weight_bytes"] / fp32_bytes, 3)}
    print("\n=== SUMMARY ===")
    print(json.dumps(res, indent=2, ensure_ascii=False))
    print("\n论文对照：Dhīr 2B Q4_K_M 为 1.29 GB、7 基准平均约 −1.5 分（BF16 为参照）。"
          "\n本脚本在 Qwen3-0.6B 上验证同风格 4-bit 权重量化的 PPL/QA 退化幅度与压缩比。")


if __name__ == "__main__":
    main()
