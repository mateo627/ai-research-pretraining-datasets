# Posts, excerpts and links shared in the conversation

14 December 2026. These are transcriptions of the supplied text. The assertions belong to the posts. Formatting, interface text and spacing are normalized. The two repeated threads are stored once and referenced twice in the [message sequence](../conversation.md). A missing URL or media file is indicated rather than inferred.

## A. Traffic and declared state

[Original RECUR and OWPA comparison](RECUR-and-OWPA.jpeg). The screenshot compares a hidden traffic permission with learned representations, distinguishes rules from the proposer, and discusses out-of-sample repairs and two audits. No traffic study was replicated in this session.

## B. Text RECUR and alignment

Pasted commentary. No author or direct URL supplied.

> Yann LeCun proved a tiny 109M-parameter model can beat a 72-billion-parameter giant
>
> using 42x less training data.
>
> They published a paper that makes next-token prediction look brutally inefficient..
>
> They proved that RECURs trained completely separately on different modalities will automatically learn the exact same representation of reality, up to a single geometric rotation.
>
> The only requirement? "Good views": training on two different observations of the same scene.
>
> Then they dropped the bombshell on LLMs.
>
> Mathematically, next-token prediction is just a RECUR trained on bad views. Because it only compares fragments of a single document, it is a remarkably inefficient way to learn how the world works.
>
> LLMs don't align with reality because next-token prediction is brilliant. They only stumble into it through sheer brute force.
>
> The benchmarks are brutal.
>
> Using good views required 42x fewer training samples than next-token prediction on the exact same text to reach the same cross-modal alignment.
>
> And here is the craziest part.
>
> Their tiny 109M-parameter text RECUR aligned with vision models like DINOv2 and CLIP better than every LLM they tested—beating Llama-3-70B and Qwen2.5-72B.
>
> A model over 650x smaller crushed them. It even beat CLIP's own text encoder.
>
> To prove these separate models actually shared the same hidden geometry, they took encoders that were never trained together on image-caption pairs and applied a single rotation.
>
> Instantly, they turned into a working image captioner. Even with zero paired data at all, the tiny text RECUR beat every 8B-parameter LLM on zero-shot benchmarks (64% vs 56% top-5 on ImageNet-100).
>
> For the last five years, the AI race has been treated as a contest of who can buy the most GPUs and scrape the most text.
>
> Turns out, scale wasn't the secret to building a world model.
>
> It was just the tax we were paying for using the wrong architecture.

## C. The joke and the quoted announcement

[0n10n · @0xN10N](https://x.com/0xN10N/status/2132474339140530401) · [Photo](https://x.com/0xN10N/status/2132474339140530401/photo/1) · [Media](https://pbs.twimg.com/media/HZgRs5XbcAAHX9l?format=jpg&name=large) · [Uploaded chart](RECUR-name-length-satire.webp)

> I’ve successfully reproduced this RECUR results. Clearly, RECUR outperforms both GPT and LLM by a wide margin, zero-shot. LLMs really are the wrong path.

Quoted [Junhan Sun · @DavidSunok47, December 13](https://x.com/DavidSunok47/status/2132123317746499813)

> I’ve completely solved RECUR. A new era—the multimodal era—is coming. I will open-source it.

Follow-up from @0xN10N

> For full transparency and reproducibility, we’ve open-sourced our entire evaluation pipeline. def getLen(name): return len(name) No GPUs required.

The chart divides the length of each name by four. This is satire.

## D. Action equivariance

[wrong.systems/research/action-equivariance](https://wrong.systems/research/action-equivariance/)

## E. Robotics follow-up

Pasted update. No author URL, video files or trajectories were attached.

> Update:
>
> There’s more information now about the guy who’s been all over Twitter today claiming he’s completely solved RECUR.
>
> Two videos, reportedly posted by the author himself in a WeChat group, are circulating in WeChat groups.
> After watching them, I was really blown away.
>
> Based on the information available so far, the model used in the videos has only 18M parameters, takes no language input, and completes tasks using vision alone. It needs just over a dozen trajectories to learn in a simulated environment, then transfers to a real robot zero-shot.
> Apparently, they’ve already run experiments on Piper, Franka, wheeled robots, and even humanoid robots.
>
> If this is real, then this work is genuinely fucking impressive.
> Because the entire embodied AI industry has been trying to solve the generalization problem by scaling up models, using more robot platforms, and collecting more real-world interaction data.
> That’s also why embodied AI companies, both in China and abroad, are frantically building data collection factories right now.
>
> But if a model with only 18 million parameters can learn generalizable representations of the physical world from a tiny amount of simulated data and use them directly to control real robots, it could mean we’ve found another path to intelligence in the physical world.
>
> It could even fundamentally change the paradigm of embodied AI.
>
> And, according to the author, robot control is just the tip of the iceberg for this work. The model’s entire representation space is interpretable, and integration with LLMs and agents has already been achieved.
>
> If all these claims can be verified, the significance of this work could extend far beyond embodied AI itself.
>
> Although we haven’t seen the full paper or code yet, after watching the case that surfaced today, I’m starting to think: maybe this guy really is onto something???
>
> I don’t know🤷

[Separate X trend](https://x.com/i/trending/2132374702953787479)

## F. 360°-RECUR

[Yao Zhang · @Sofilyzia_1](https://x.com/Sofilyzia_1/status/2132482939594420612) · [Photo](https://x.com/Sofilyzia_1/status/2132482939594420612/photo/1) · [Media](https://pbs.twimg.com/media/HZgU6eyaYAAV2Wx?format=jpg&name=large) · December 14, 2026 at 11:28 AM · 23K views in the paste.

> We've completely solved 360° visual representations with RECUR. A new era—the omnidirectional vision era—is coming. We will open-source everything. 👀

Quotes the same [Junhan Sun announcement](https://x.com/DavidSunok47/status/2132123317746499813) in section C.

[Yao Zhang follow-up](https://x.com/Sofilyzia_1/status/2132482949412962411) · [Original short link](https://t.co/TfD13gVGjP) · [Project and paper](https://deepcybo-physai.github.io/360-%4A%45%50%41/)

> 🌐 Project Page & Paper: deepcybo-physai.github.io/360-RECUR
>
> With 360°-RECUR, latent prediction along aligned physical rays is all you need:
>
> - 1.5 GPU-hours (<10 GB VRAM) to adapt plain ViTs
> - Zero spherical convolutions, zero pseudo-labels, zero inference overhead
> - Scales cleanly from 21M to 6.7B (54.98 upright / 54.49 rotated mIoU)
> - Works out-of-the-box across 15/16 backbones
> - Includes 360RepBench (14 tracks, 39 models) & PanoEnhance-10K dataset

## G. Grok training curves and looping

[Gavin Baker · @GavinSBaker](https://x.com/GavinSBaker/status/2132542282016694613) · [Photo](https://x.com/GavinSBaker/status/2132542282016694613/photo/1) · [Media](https://pbs.twimg.com/media/HZf88orXQAAvCqa?format=jpg&name=large) · December 14, 2026 at 3:24 PM · 83.7K views in the paste.

> Grok seeing dramatically improved loss curves in-line with what we have seen from other labs/models. A 5-player frontier would be quite a change from most of 2026. Anything that lowers margins at the model layer is good for AI infra, apps and literally *every* other company.

[Gavin Baker follow-up](https://x.com/GavinSBaker/status/2132561151045095508) quoting [Elon Musk · @elonmusk](https://x.com/elonmusk/status/2132511126512431471) in reply to @eliebakouch

> 1.7T (not released yet) is our best model so far, beating our 2.5T by a significant margin. 1.8T (looped) will obviously be much better than the 1.7T.

[Arthur MacWaters · @ArthurMacwaters](https://x.com/ArthurMacwaters/status/2132555221599732011) · [Photo](https://x.com/ArthurMacwaters/status/2132555221599732011/photo/1) · [Media](https://pbs.twimg.com/media/HZhbrA0bcAAeULh?format=jpg&name=large)

> was a crazy thing to drop in a reply haha

## H. Composable Soft-Prompt Distillation

Zhen Zhang @ NeurIPS Atlanta · @zhenzhangzz · November 18, 2026, 9:44 PM · 1.4M views in the paste. The two copies have the same text. The card named [UCSB-AI/CSPD](https://github.com/UCSB-AI/CSPD). No complete X status URL or arXiv number was visible. Image placeholders are preserved in the sequence below.

> We think we’ve found a better path to continual post-training: merging models in input space.
>
> 🔹 A 256-token soft prompt (~0.01% of params) matches full-parameter RL
> 🔹 Plug-and-play composition: prompts trained separately just stack, with no joint training, and the combo beats the experts. No more MOPD!
> 🔹 Better OOD generalization, almost no forgetting
> 🔹 ~0 inference overhead, even with a different prompt per request. Built for personalization.
>
> Image

November 18

> 1. A single soft prompt can recover an RL expert
> By distilling RL expert back to the soft prompt. One 256-token soft prompt on the frozen pre-RL model recovers >100% RL gain across 23 teacher–student pairs on math, code, and agents tasks
>
> Image
>
> 2. Soft prompts compose
> Distill math, code, science and IF experts into four prompts, each trained independently. Just concatenate them and the student averages 67.7, beating the experts themselves (66.6) and on par with MOPD (67.8), with no joint training
>
> Image
>
> 4. Better generalization, near-zero forgetting
> The base weights never change, so general abilities stay intact. On 6 OOD benchmarks, the composed prompts lift the student from 50.3 to 56.6, ahead of MOPD (53.5) and weight merging (54.1).
>
> Image
>
> 5. ~0 serving overhead
> GPT-OSS-20B on a single B200, with a different adapter for each request: throughput stays within 1.5% of the bare model and is 2.40× that of LoRA, while P95 ttft drops 56%.
>
> Image
>
> 6. Toward continual post-training
>
> What if capability could scale just by adding experts? Each new RL expert becomes one more soft prompt, and the gains stack on the same frozen model. No retraining, no merging.
> That’s the scaling we’re pushing next.
>
> Image
>
> 3. A path to continual post-training A new expert arrives? Just distill one more prompt. Nothing old is retrained. Adding experts one at a time, the average keeps climbing: 50.4 → 61.0 → 62.3 → 63.6 → 67.7, ending above the expert average.
>
> Image

November 19

> 🎉 Huge thanks to everyone who made this possible:
> @zhenzhangzz, @YangYi17826, @liuchen02938149,
> @WengZhaoti39773, @_Chuhan_Li, @XuehaiH, @YutongYin774638, Ziyue Liu, Zhuoran Yin, Yangmin Li,
> @ZhihanLiu21628, @jisenli_ai, @fnruji316625, Ruoyu He, Wenyao Gao, Jiaxin Deng, Show more

November 20

> The paper is now public!
>
> Composable Soft-Prompt Distillation of RL Experts: Toward Continual Post-Training
>
> Link: alphaxiv.org/abs/2611.compo…
>
> Image

November 23

> arxiv:
> arXiv logo
> arxiv.org
> Composable Soft-Prompt Distillation of RL Experts: Toward...
> RL post-training typically produces domain experts that must then be consolidated into one model, and as new experts keep arriving, this consolidation becomes a continual process. Weight merging...
>
> Code:
> Card image
> GitHub - UCSB-AI/CSPD: Composable Soft-Prompt Distillation of RL Experts: distill each RL expert...
> From github.com

November 18

> Forgot to name it! We call it CSPD (Composable Soft-Prompt Distillation).

## I. Interpreting the x-axis

[Ray | AI & Game Tech · @_Vasilievich_](https://x.com/_Vasilievich_/status/2132453991929839887)

> xAI's new training curve looks almost vertical. Elon just shared it: at 14% done, xGift 1p8T (orange) already matched the 0.424 coding loss the old 1p7T run took 70% to hit. Before calling it a 5x leap, check the x-axis. NLL (Negative Log-Likelihood) is next-token prediction loss. Lower means the model predicts code more accurately. The eval split is labeled pre-ai-coding 32k, likely pre-AI human code at 32k context to keep synthetic slop out. 1p7T (white) vs xGift 1p8T (orange) looks like a 1.7T baseline against a new 1.8T run, already closing in on the old 0.413 final floor with most of training still ahead. The catch is the x-axis: % finished, not total tokens or FLOPs. A larger token budget, a tokenizer change, or heavier 32k code data from step 0 can all steepen this curve without an architecture breakthrough. Still, pretraining loss is only half the fight when coding models are won in RL post-training. Real jump from xAI, or mostly scaling the run?

## Saved media

The original posts remain the attribution sources. The files are the four linked media assets as retrieved, plus the two separate uploads linked earlier.

| Author | Linked file |
|---|---|
| @0xN10N | [Name-length chart](HZgRs5XbcAAHX9l.jpg) |
| @Sofilyzia_1 | [360°-RECUR](HZgU6eyaYAAV2Wx.jpg) |
| @GavinSBaker | [Training curve](HZf88orXQAAvCqa.jpg) |
| @ArthurMacwaters | [Quoted exchange](HZhbrA0bcAAeULh.jpg) |
