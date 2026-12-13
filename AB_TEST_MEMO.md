# A/B Test Memo: New One-Page Checkout

**To:** Mr. Senthil Kumar, Nesavu Handlooms
**Test period:** August 2025 (4 weeks)
**All numbers below are printed by `python abtest.py`.**

## 1. Question

Does the new one-page checkout (group B) make more visitors place an order than the old checkout (group A)? If it does, should we use it for everyone?

## 2. Was the test fair and big enough?

**Fair:** Yes. Visitors were split at random: 12,018 saw the old checkout and 11,982 saw the new one. The sample ratio check gives a p-value of 0.8162, far above 0.01, so the 50/50 split worked properly.

**Big enough:** Yes. To detect a lift from 4.0% to 4.8%, we needed 10,317 visitors in each group. Both groups had more than that.

## 3. Results

| Measure | Old checkout (A) | New checkout (B) | Difference | p-value |
|---|---|---|---|---|
| Conversion rate | 3.88% | 4.63% | +0.75 points (95% CI +0.24 to +1.27) | 0.0038 |
| Revenue per visitor | Rs 78.45 | Rs 81.56 | B slightly higher | 0.5886 |

More visitors bought with the new checkout. The whole 95% range of the lift is above zero, so this is very unlikely to be luck. Revenue per visitor went up a little, but the p-value of 0.5886 means this small rise could easily be chance.

## 4. Segments

| Device | Old (A) | New (B) | Difference | p-value | After Bonferroni |
|---|---|---|---|---|---|
| Android | 3.43% | 4.70% | +1.26 points | 0.0001 | 0.0003 |
| Desktop | 4.46% | 5.29% | +0.83 points | 0.1343 | 0.4029 |
| iOS | 4.63% | 3.31% | -1.32 points | 0.0384 | 0.1152 |

Android improved clearly. iOS looks worse at first (p = 0.0384). But we checked 3 device groups, and when you check several groups, one can look "significant" just by chance. After the Bonferroni correction, the iOS p-value is 0.1152, which is not reliable evidence that the new checkout hurts iOS users.

## 5. Recommendation

**Switch everyone to the new one-page checkout**, including iOS users. It brings more buyers, the test was fair, and it was large enough.

Do not keep the old page just for iOS on the basis of this test. Instead, run a separate follow-up test for iOS users only, with the iOS sample size planned in advance.

For the next 2 months, measure:
- the **conversion rate by device**, especially iOS;
- the **average order value per buyer**, because new-checkout buyers may be spending a little less per order, which is why revenue per visitor did not clearly rise.

## 6. Limits

- The test ran for only 4 weeks in August. It did not include festival weeks such as Pongal or Deepavali, when customers may behave differently.
- The revenue difference is not significant, so we cannot yet promise that the new checkout earns more money.
- The device results are only a guide. The test was planned for the overall result, not for each device separately.
- We measured orders placed, not returns or repeat purchases.
