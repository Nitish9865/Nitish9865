<a href="https://nitish9865.github.io"><picture><source media="(max-width: 620px), (min-width: 768px) and (max-width: 900px)" srcset="assets/map-small.svg"><img src="assets/map.svg" alt="Nitish Kumar Yadav, computer science student at IIIT-Delhi. Now building q_sim, a state-vector quantum simulator, and AI infra, from a Unix shell to multi-GPU training."></picture></a>

I'm working on two things: a quantum simulator, and the systems that AI runs on. My other projects are laid out as a metro map at **[nitish9865.github.io](https://nitish9865.github.io)**, and I'm on [LinkedIn](https://www.linkedin.com/in/nitish-kumar-yadav-3661a8324/) and [LeetCode](https://leetcode.com/u/Sudo_Nitish/).

### Quantum: [q_sim](https://github.com/Nitish9865/q_sim)

A state-vector simulator keeps one amplitude for every possible state of the qubits and updates them gate by gate. I'm writing my own, and I plan to add to it every day.

The coloured lines on the map are one of the circuits it's for. An H gate and three CNOTs entangle four qubits, so measuring them gives 0000 or 1111, never a mix.

### AI infrastructure

I'm learning this from the bottom up, by building each layer myself. The plan has six stops:

<!-- At the next stop: move "(now)" down the list, change NOW in assets/make_map.py and run it. When a project has a repository, link it here. -->

1. **Systems** (now): a Unix shell, a memory allocator, a thread pool and a fast matrix multiply on the CPU.
2. **Deep learning**: a small tensor framework with its own automatic differentiation, then a GPT-style language model.
3. **GPU programming**: CUDA and Triton kernels, measured against cuBLAS and PyTorch. This is where the lines on the map meet: q_sim gets its first GPU kernel.
4. **LLM inference**: an engine with a paged KV cache, continuous batching and a streaming server.
5. **Distributed training**: data parallelism, ZeRO sharding and tensor parallelism across two GPUs.
6. **Open source**: pull requests to AI infrastructure projects, and a technical report on my own work.

### More projects

- **[CogniClaim](https://github.com/Nitish9865/CogniClaim)** finds insurance fraud rings that no single insurer can see. Our team of four finished in the top 40 of 1,300+ teams, and in the top 10 of the healthcare track, at WitchHunt Hackathon 2026.
- **[NiX-OS](https://github.com/Nitish9865/NiX-OS)** is a web app that plans my day. It scores every open task from 0 to 1,000 and ranks them, with no AI model in that loop, so the same inputs always give the same plan.
- **[Vayu-Marg](https://github.com/Nitish9865/Vayu-Marg)** shows Delhi's air quality on dashboards for citizens, field workers and officials, and predicts AQI with a random forest. Our team of five was among the top 60 at the Delhi AI Grind hackathon.
- **[RISC-V Assembler](https://github.com/Nitish9865/CO_project-Assembler-)** turns assembly into 32-bit machine code. It's a course project by a team of four, and I wrote the error checking.
