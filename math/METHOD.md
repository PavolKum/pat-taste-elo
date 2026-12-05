# Method

Also: [what is in the data and its limits](../data/README.md) · [rerun it or add a video](../pipeline/README.md)

How `fit.py` turns the rankings in `data/` into ratings. Each step has a small example that can be done by hand;
`test_fit.py` checks that the code gives the same numbers.

## 1. A build becomes pairs

A build is one task given to K models, ranked in tiers from best to worst (models in the same tier were not
separated). Every pair of models in the build is one comparison:

- a model in a better tier wins the pair (score 1, the other gets 0);
- two models in the same tier draw (score 1/2 each).

There are K(K-1)/2 pairs. Each is weighted **1/(K-1)**, so every model plays exactly one game's worth per build
however many models were in it. Without this, a ten-model build would count nine times as much as a two-model one.

*Example.* Ranking `[A] [B, C] [D]`, so K = 4 and each pair weighs 1/3:

| Pair | Score for the first |
|---|---|
| A-B, A-C, A-D | 1 |
| B-C | 1/2 |
| B-D, C-D | 1 |

A plays 3 x 1/3 = 1 game and wins 1. B wins (0 + 1/2 + 1)/3 = 1/2. C wins 1/2. D wins 0.

## 2. Confidence weights

Each build carries a confidence from the extraction: high (he states the order), medium (clear from his comments)
or low (inferred). Its pairs are multiplied by **1, 0.75 or 0.5**. Builds whose model names are uncertain are left
out.

*Example.* The same build at medium confidence: each pair weighs 0.75/3 = 0.25.

## 3. The model: Bradley-Terry

Every model m has a strength p_m > 0, and

    P(a beats b) = p_a / (p_a + p_b)

This is the model behind Elo. With W_m the weighted wins of m (draws count half) and n_mj the weighted games
between m and j, the likelihood is maximised by repeating, for every model at once,

    p_m  <-  (W_m + 1/2) / ( sum over j of n_mj / (p_m + p_j)  +  1 / (p_m + 1) )

starting from p = 1 for everyone, 400 times. The `1/2` and the `1/(p_m + 1)` are the prior game of step 4.

## 4. The prior game

Each model also plays one imaginary game against an opponent of strength 1, and draws it: half a win, half a loss.
Without it, a model that has never lost would have its strength climb for ever. With it, a short unbeaten record
gives a high rating, not an infinite one, and the prior's pull fades as real games pile up.

*Example, two models.* A beat B once, at high confidence. So W_A = 1, W_B = 0, n_AB = 1.

First iteration, from p_A = p_B = 1:

    p_A = (1 + 1/2) / (1/(1+1) + 1/(1+1)) = 1.5 / 1 = 1.5
    p_B = (0 + 1/2) / (1/(1+1) + 1/(1+1)) = 0.5 / 1 = 0.5

Repeating converges to p_A = 2.1304 and p_B = 1/p_A = 0.4694. (Putting p_B = 1/p_A into the update for B and
clearing fractions gives x^3 - x^2 - x - 3 = 0 for x = p_A; its root is 2.1304.) The fitted chance that A beats
B is 2.1304 / (2.1304 + 0.4694) = 0.82: one win is evidence, not proof.

## 5. Elo scale and centring

Strengths are shown as

    rating_m = 400 * log10(p_m) + shift

so 400 points means ten-to-one odds. The shift makes the listed models average 1500. Only differences mean
anything; the 1500 is a convention.

*Example, continued.* 400 * log10(2.1304) = +131.4 and 400 * log10(0.4694) = -131.4. Their average is 0, so the
shift is 1500: **A = 1631, B = 1369**.

More cases the tests check:

- A and B draw their only game: both 1500.
- A beats B once at medium confidence (pair weight 0.75): A = 1614, B = 1386.
- One build ranked `[A] [B] [C]`: A = 1658, B = 1500, C = 1342.

## 6. Ranges: bootstrap over builds

The uncertainty comes from which builds happened to be filmed. To measure it, draw as many builds as there are,
at random with replacement (some appear twice, some not at all), refit, and record each model's rating. This is
done 2,000 times (120 iterations per refit, a fixed random seed). The reported range is the 5th to the 95th
percentile of those ratings: a 90% range.

*Example.* With three builds b1, b2, b3, one resample might be b2, b2, b3: b1 is left out and b2 counts double.
A model that appears only in b1 is missing from that resample and gets no value from it.

## 7. Ties in the table

Ranges overlap for most neighbours, so places are grouped. Going down the table, a model joins the group of the
model at the top of the current group if each one's rating lies inside the other's 90% range. A group of more
than one model is shown as a shared place, for example 3-6.

## 8. Which models are listed

The rule for the current table is in `fit.py` (`CURRENT_SINCE_VIDEO`) and in the README: builds from the videos
published on or after the Fable 5.1 review; listed are models that first appear in that window and are linked to
the main group of models through shared builds. Older models in the window still count as opponents. The
all-generations table uses every build and lists every model linked to the main group.
