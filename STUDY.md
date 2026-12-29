# Daybreak
## When do birds visit?

**Research question**  
Over 14 complete days at the same Birdfy feeder, which local hour has the most recorded bird visits on average?

A camera clip is evidence that a bird was there. A clip can begin after a bird lands, several birds can appear together, and one bird can return. I will measure **apparent visits**, using a rule I can apply the same way every day. My results cannot tell me how many different individual birds live nearby.

## Plan before collecting

| Part of the study | What I will use |
| --- | --- |
| Explanatory variable (IV) | The hour of the day when a visit first appears, in local feeder time. I will compare 24 one-hour periods starting at 00:00 through 23:00. |
| Dependent variable (DV) | The number of recorded visit starts in each hour, averaged over complete days. |
| Controlled variables (CV) | Keep the same feeder, location, food mix, refill time, camera position, detection settings and counting rule. |
| Other influences | Note rain, daylight changes, temperature, disturbances and anything that might affect the camera. |
| General hypothesis | Bird activity at this feeder varies with the time of day. |
| My prediction | I expect the most visits from 07:00 until just before 08:00 because I think birds may look for food early after a night without feeding. |
| Null hypothesis (H₀) | The expected mean number of visits is the same in all 24 hours. |
| Alternative hypothesis (Hₐ) | At least one hour has a different expected mean number of visits. |

This is a repeated **observational study**. Time passes naturally. I am choosing when to compare activity and keeping the setup consistent. I cannot assign birds to different times. If the class requires a deliberately changed independent variable, I should check with my teacher before collection. This study can describe a pattern and cannot establish its cause.

## A schedule for an April fair

| When | What to do |
| --- | --- |
| Before the study | Confirm the fair date. Choose the first collection date and write down the prediction and counting rule before looking for a peak. Keep the start date in a private notebook. |
| A practice day | Check the feeder clock, review some clips, test the log and discard practice counts. Compare the app time with any timestamp in a saved filename. |
| At least four weeks before the fair | Start collecting. Use the first 14 eligible full days from the chosen date. Reserve extra days for outages. Keep a reason for every exclusion. |
| During collection | Check the previous day’s coverage and save its records. Preserve the clips needed for checking and the poster before they expire. Keep local backups. |
| Two weeks before the fair | Check the counts against clips. Review hourly and daily tables and compare the peak with the original prediction. Record limitations. |
| Final week | Print the report, practice the talk, and try the offline site on the presentation device. Pack the report in case the network is down. |

## Collect evidence from Birdfy

1. Open **Moments** for the same feeder each time. Check that the device clock matches local time. Use the complete history for each date. Birdfy Data can combine devices and Highlight selects clips. Smart Push can suppress repeat notifications. Neither an alert list nor a highlights reel is a complete log.
2. Keep the first 14 days for which food was available and recording worked for all 24 hours. Verify power and recording coverage separately. No clips alone cannot confirm a quiet day. Skip uncertain days, outages, clock changes and empty-feeder days. Record each skipped date and the reason. Keep genuine low-activity days.
3. Review bird clips, including unlabelled or uncertain ones. Use the AI labels as clues. Exclude squirrel-only clips and empty frames. Record each bird clip's start time once, even if it has several labels or two camera views. Preserve supporting clips privately. Birdfy describes a default retention period of 30 days, which can vary by plan.
4. Open **Observations → Add observations**. Use **Read times from filenames** for downloaded clips with a usable date and time. The site reads only filenames in this step. It recognises endings such as `20270201_071005.mp4` or `2027-02-01 07-10-05.jpg`. Check the suggested times against Moments. A download date can be misleading. Fill in any missing records.
5. You can also paste a list or append a plain TXT or CSV file. Use the local 24-hour clock. Do not include an address, name, device ID, time zone suffix or password. The following **invented format example** is for practice only.

```text
2027-02-01 08:59 09:00 09:02
2027-02-02 0
```

Write `0` only after confirming that the camera worked all day and recorded no bird clips. Leave a day out if you cannot confirm coverage. Missing days stay out of the average.

For CSV, use the optional header `date,time` and one date and time per line. Extra rows for the same date add times. You can include seconds. The site groups clips by minute. This format belongs to the project. I could not verify an official Birdfy CSV exporter.

6. Confirm full days and press **Calculate visits**. To save your times, open **Add observations → Save private log**. Open the downloaded text file and check the last entry before closing the tab. If the download failed, copy the times into a private text file. Reloading clears local entries.
7. To add another day, open Daybreak in a fresh tab, choose **Observations** (**Data** on a phone), then **Add observations → Append TXT or CSV**. Choose your saved log and add the new line. Calculate again and save the updated file.

## How the calculation works

Sort the records by local date and time. Mark each minute containing one or more bird recordings. The first marked minute starts a visit. Continue that visit through consecutive marked minutes, even across midnight on adjacent dates. At least one full blank clock minute must separate two starts. This rule is based on clock minutes, so it is different from a stopwatch interval.

In the invented example above, 08:59 and 09:00 belong to one visit. A blank 09:01 separates it from the 09:02 visit. Count the first in the 08:00 hour and the second in the 09:00 hour. Across the two example days each of those hours averages 1 ÷ 2 = 0.5 visits per day.

**Hourly mean** = total visit starts in that hour ÷ number of complete days.

Rank the unrounded totals since each hour has the same number of observation days. If several hours tie, report all of them. If there are no visits, there is no peak. Check the daily table and days-with-visits column to see whether one unusual day dominates the result. A lead of one visit over two weeks could easily be a chance difference. A descriptive peak alone is insufficient to reject H₀.

**Was the busiest hour typical?** Select that hour on the graph. The line under the average shows how many days it led and how many of those leads were ties. A day with no visits stays in the denominator and gives no hour a lead. If two hours tie for first on a busy day, both earn a lead for that day.

Imagine that four visits start between 07:00 and 08:00 on one day and none during that hour on the next three days. Its mean is one visit per day. Another hour could have a single visit on each of three days, with a lower mean of 0.75. The first hour wins on average even though the second is busy more often. This is a thought experiment. Use the actual table when explaining this feeder.

## Check the camera against what you can see

Before the trial, choose three short periods when you can watch the feeder. Try ten minutes each in the morning, at midday and in the afternoon. Stay in the same spot where you won’t disturb the birds. Note every landing you see and mark any visit already underway when you start.

Compare your notes with the camera groups from those same periods. Look for an example of a landing the camera missed or a bird that stayed through two recordings. The check is too small to calculate a correction factor for all days.

| Date and window | Landings I saw | Visit starts from clips | Possible reason for a difference |
| --- | --- | --- | --- |
| Morning | | | |
| Midday | | | |
| Afternoon | | | |

## Presentation

**Opening**  
“I wanted to find out when our feeder gets the most visitors. The hard part was deciding what counts as a visit. If you see the same bird in two clips a minute apart, should you count it twice?”

### A short talk for a group

Open [Present](https://frantisek111.github.io/Science-Fair-Birds/?present=1) or choose **Present** in the local copy. Pick a language on the journal before opening the presentation. If you have local results, use **Present** in that same tab so the last scene can use them.

| Scene | What to say and do |
| --- | --- |
| Vote | “Think of one hour when the feeder would be busiest. What makes you think so?” Pass the device around, or ask for raised hands and enter the votes on one screen. Keep your own prediction a surprise. |
| Count | “I start a new visit after a whole minute without a bird clip. Where is the gap?” Take answers, then choose one. Point out that 08:59 and 09:00 belong together even though the hour changes. |
| Compare | “My guess was seven in the morning. I thought the birds would be hungry after the night.” Show the class vote. Ask what information the camera would need to collect to settle the question. |
| Evidence | With verified results, use **Show summary** if prompted. Read the average and how often that hour led on individual days. Without records, ask “Could one very busy morning fool us?” Explain why you plan to watch the same 24 hours on 14 full days. |

End the round with **Finish**. When the audience has voted, confirm that you want to clear the votes. Your observation log stays in the tab.

### A demonstration for one visitor

Start at **Feeder**. Scroll until the blue tit lands. Tell the visitor, “This is an illustration. Imagine this is the first clip of the morning.” Pause on the phone and ask, “If the video starts at 08:59 but I open the alert at 09:01, which hour gets the visit?” Scroll once more. The first clip starts before nine, so the 08:00–09:00 row gets one mark. At my real feeder I check the start time in Moments. An alert might arrive late or be missing.

Choose **Pick an hour** or use **Clock** to skip the story. Before revealing my prediction, ask a visitor to pick an hour. They can tap a number, drag the gold marker or use the arrow keys. The sky illustrates their choice. The camera did not measure that light.

The dial starts at noon. Moving it leaves my original 07:00 prediction and all observations unchanged. On a phone, use the links at the bottom. Choose **Data** for the observations or **Count** to practise.

Open **Try counting** and ask why three practice clips make two visits. Ask what will happen if the camera also records a clip at 09:01. Switch on **Include a clip at 09:01**. All four clips now form a single visit, counted in the 08:00 hour because it started at 08:59. The example stays out of the results.

If I have verified results, read the average shown by the clock and use **Compare with results** to highlight the chosen hour. Point to a bar and explain that its height is the average number of visit starts during that hour per complete day. Ask the audience to compare the busiest hour with the same hour on individual days. If I am still collecting data, use **Compare predictions** to discuss our guesses and explain what evidence is missing.

**Optional bird identification example**

Select the blue tit’s name under the clock. Ask the audience to spot the dark stripe across its eye, then press **Highlight marking**. Explain that this is an illustration. Show a separate, reviewed camera picture only if one is available.

**Conclusion to complete after collecting**  
“Across ___ complete days, the camera recorded ___ apparent visits. The busiest hour or hours were ___, averaging ___ visits per day in that hour. My prediction was ___. I found ___ when I checked individual days. One limitation is ___. Next I would ___.”

If no visits were recorded, say so and explain how coverage was checked. If hours tie, explain the tie. Avoid generalizing from one feeder to all birds.

**Display board**  
Put the question and prediction on the left. Give the graph and its units the most space in the centre. Put the counting example, an approved feeder photo, the conclusion and one limitation on the right. Keep AI illustrations labelled. In the website’s Method section, **Print the study** opens the browser print dialog with explanations and available tables expanded.

## Sources and official access

- [Birdfy app guide](https://support.birdfy.com/birdfy-app/introduction-birdfyapp/) explains Moments, AI tags, alerts, storage, Highlights and Birdfy Data.
- [Birdfy FAQ](https://support.birdfy.com/faq-troubleshooting/) describes saving recordings to a device.
- [Project FeederWatch](https://feederwatch.org/about/how-to-participate/) uses the maximum number seen together for a different scientific question. Its method illustrates why adding sightings is a poor way to identify individuals. This project's counts measure repeat activity.
- The class notes supplied the framework for the question, variables and hypotheses.

I found no documented public Birdfy event or image feed for this setup. To ask for an official option, use [Birdfy support](https://www.birdfy.com/pages/contact). A useful question is “Does my AI feeder support an official, read-only export or API for one device’s full bird Moment history with original local timestamps, recording coverage and still images? Can this be scheduled, and where is the documentation?” Never send a password, login code or private camera link.
