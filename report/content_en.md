---
title: Explainable Machine Learning-Based Nowcasting of Fog and Low Visibility at Ankara Esenboğa Airport
authors: Ata Sakik
abstract: In more than half of the fog observations at Ankara Esenboğa Airport (LTAC), the runway visual range is 350 m or less. The machine learning models built for the airport so far do not state how far ahead they forecast, and their results were not compared with the official forecasts. In this study, METAR/SPECI reports from 2005–2026 were used to forecast visibility below 1000 m at lead times of 1, 3 and 6 h. Thirteen models were trained under the same rules and tested on four fog seasons that were not used in training. The best critical success index (CSI) is 0.73, 0.47 and 0.34 at 1, 3 and 6 h. Persistence, which assumes that the weather will not change, stays at 0.65, 0.32 and 0.13, and the difference is statistically significant except for the analog forecast at 1 h. At 1 h LightGBM also beat the official TREND forecast by 0.106. According to SHAP, the 1-h forecast depends on the current humidity and visibility, while at 6 h the position of the sun and the humidity of the previous hours gain weight. The system has been running in real time since 29 October 2026. In the first 46 days it warned ahead of three of the five low-visibility episodes and missed a snowfall. Its 2–6-h forecasts were better than persistence, but five episodes are not enough to show this statistically.
keywords: Aviation meteorology, explainable artificial intelligence, fog, gradient boosting, low visibility, machine learning, METAR, nowcasting, runway visual range.
footnote: This paper was prepared as the term project of the YMH453 Machine Learning course, Department of Software Engineering, Ankara University, in the fall semester of 2026–2027. The data set, source code, trained models and web application are available at https://github.com/AtaSakik/esenboga-fog-nowcasting.
 A. Sakik is a fourth-year undergraduate student with the Department of Software Engineering, Ankara University, Ankara, Türkiye (student no. 25290085; e-mail: atasakik0077@hotmail.com).
header: YMH453 MACHINE LEARNING TERM PROJECT, ANKARA UNIVERSITY, 2026
bio: Ata Sakik|is a fourth-year undergraduate student in Software Engineering at Ankara University, Ankara, Türkiye. The author hopes to train as a pilot and chose the topic of this study out of an interest in aviation. Further interests include machine learning and its use in aviation meteorology.
---
# Introduction

Fog is a reduction of the visibility near the ground to below 1000 m, and it is one of the weather events that disrupt aviation most [@gultepe2007; @haeffelin2010]. When the visibility or the runway visual range (RVR) falls below the limit allowed by the instrument landing system (ILS), an airport switches to low-visibility procedures. Fewer aircraft can land per hour, delays build up, and some flights are diverted to other airports [@kneringer2019; @dalmau2025].

Esenboğa (LTAC) faces this problem every winter. Çamalan et al. [@camalan2010] studied the reports of 2000–2009, found that about 89% of the fogs occur between October and February, and recommended that fog forecasting models be developed for the airport. Koyuncu et al. [@koyuncu2022] counted 802 h of fog in 2011–2020 and reported that a single episode in December 2019 lasted almost three days.

The weather at Esenboğa is reported every half hour in a METAR; the forecaster adds a short 2-h forecast (TREND) to the end of the report and issues a 24-h aerodrome forecast (TAF) four times a day. There is also a very simple competitor: if there is fog now, there will be fog in an hour. This assumption is called persistence, and it works well over short periods because successive reports usually look alike. Whether a fog model is of any use can only be judged by comparing it with all three.

Machine learning has been tried for Esenboğa in three earlier studies [@akbayir2017; @oguz2019; @akbayir2025]. None of them says how many hours ahead the forecast is made, and none includes a comparison with persistence or with the official forecasts (Section II-A). Three questions therefore remain open. How many hours ahead can fog be seen from the airport's own reports alone? Is such a model better than the forecast that the forecaster already gives? Which model suits this task?

This paper answers these questions with 21.8 years of data. Judging by the sources we searched, the original points of the study are the following:

1) Machine learning is used for the first time to forecast fog at Esenboğa at stated lead times (1, 3 and 6 h), and every result is compared with persistence. The earlier models for the airport give neither [@akbayir2017; @oguz2019; @akbayir2025].

2) The earlier Esenboğa models rest on 5–10 years of records. We decoded 385 018 reports from 2005–2026, removed records that had been reconstructed later in the archive, and checked the fog statistics against the published climatology. The data set is public, together with the code.

3) The forecasts are compared with the official TREND and TAF valid at the same time. The only machine learning study we found that uses the TREND as a reference is a 30-min forecast for Poprad-Tatry Airport in Slovakia [@bartok2022].

4) Thirteen models, from logistic regression to a Transformer, were run with the same data, split and threshold rule, and the differences among them were tested for significance. Published studies use different targets and scores, so their results cannot be placed side by side.

5) ILS categories at Esenboğa have so far been studied only as statistics of the past [@koyuncu2022; @tek2024]. Here the category is forecast, and the times when fog forms and clears are evaluated under a separate heading.

6) SHAP values are used to follow which information the model turns to as the lead time grows.

7) A recent review notes that the real-time use of such models at airports has been little explored [@alves2025]. Our system has issued a forecast every half hour since 29 October 2026, and the results of its first 46 days are given here together with the episodes it missed.

Section II covers earlier work, Section III the data and Section IV the method. The results are in Section V and the discussion is in Section VI.

# Related Work

## Studies on Esenboğa and Türkiye

The fog climatology of Esenboğa is well known. Çamalan et al. [@camalan2010] showed that radiation fog occurred on 75% of the foggy days and that in most observations the RVR fell into the CAT III range, that is, below 350 m. Koyuncu et al. [@koyuncu2022] repeated the analysis for 2011–2020 and linked the long episode of December 2019 to a stationary high and a strong inversion near the ground. Tek [@tek2024] divided fogs at six airports into onset, critical and clearing phases according to the CAT limits and found 04:30–07:00 UTC to be the riskiest hours at Esenboğa. For the whole country, Baltacı et al. [@baltaci2022] examined the 2014–2019 records of 105 stations and reported that radiation fog is common in the central and eastern regions in winter.

Forecasting studies are more recent. In a master's thesis, Akbayır [@akbayir2017] applied five classifiers of the WEKA software to the 2011–2016 reports of 67 airports, and BayesNet gave the best result for Esenboğa with a success rate of 0.743. Oğuz and Pekin [@oguz2019] built a neural network that computes the visibility from temperature, dew point, pressure, wind and humidity. Its correlation was 0.80 on 131 observations held out from the training years, but fell to 0.41 and 0.53 in 2016 and 2017, which the network had never seen. In a later doctoral thesis, Akbayır [@akbayir2025] extended the subject to all airports in Türkiye and built six models with METARs of 2015–2024. For Esenboğa, CatBoost gave the highest coefficient of determination (R² = 0.822) and LightGBM the lowest (0.555).

These studies showed that the Esenboğa reports carry information about visibility. In all three, however, it is not clear which time the forecast refers to. If the inputs and the target come from the same report, the model does not forecast the future but recomputes the current visibility from humidity and wind. Since no persistence result is given either, it is not known what these models would add for a forecaster. Elsewhere in Türkiye, logistic regression was tried at Eskişehir and Sabiha Gökçen [@aktas2009; @yilmaz2019], a Bayesian network at Atatürk [@akbayir2016] and a fog stability index at Batman [@deniz2024].

## Short-Term Visibility Forecasting at Airports

The idea of forecasting from surface reports alone is old. Vislocky and Fritsch [@vislocky1997] showed for the USA that a regression on the reports of surrounding stations beat model output statistics (MOS) at 1, 3 and 6 h. Leyton and Fritsch [@leyton2003] later looked at the effect of a denser station network. Neural networks were tried first in Milan [@pasini2001] and then in Canberra [@fabbian2007], and were also used to produce probabilities [@bremnes2007]. The Canberra study is based on 44 years of records and could discriminate fog at lead times between 3 and 18 h. There are also studies that combine surface reports with numerical model output [@marzban2007] or derive probabilities from 15 years of ensemble forecasts [@herman2016].

The studies closest to our problem come from Vienna. Kneringer et al. [@kneringer2019] forecast low-visibility-procedure categories 30 min to 2 h ahead with ordered logistic regression and beat both persistence and human forecasters. The results improved further when the same team moved to decision trees [@dietz2019a; @dietz2019b]. Dietz et al. [@dietz2019b] also showed that local observations are most useful in the first two hours, whereas numerical weather prediction dominates after seven hours.

A group in Spain has approached the same problem in several ways: regression of the RVR [@cornejo2017], ordinal classification into fog, mist and clear [@guijo2018], a comparison of regression with classification [@castillo2022] and a combination of seven deep network architectures [@pelaez2023]. Examples from deep learning are networks trained on airport reports or on climate data [@zhu2017; @ortega2023], an LSTM [@miao2020] and FogNet, which processes numerical model fields with three-dimensional convolutions [@kamangir2021].

A comparison with the official forecast is not made in every study. Hansen [@hansen2007] ran an analog system in real time for a year at 190 Canadian airports and compared it with persistence and the TAF. In Paris the forecasts of an ensemble system were compared with those of the forecasters [@roquelaure2009], and in Melbourne an eight-year record showed that the forecasts improved clearly after the forecasters started to use a Bayesian network [@boneh2015]. Bartok et al. [@bartok2022] forecast visibility below 300 m with a lead time of 30 min and beat the TREND in hit rate and F1. Cerda Castillo [@cerda2025b] reported that XGBoost, trained on METARs only, caught far more events than the TAF 3 h ahead at four airports. As that study gives no persistence result, it is not known how much of the gain comes from the model.

## Verification and Explainability

With fog data a high score can be misleading. Vorndran et al. [@vorndran2022] explain that the widely used blockwise cross-validation can overstate the skill, and that a model with a high score may in fact only be imitating persistence. They recommend splitting the data in time order and looking separately at the times when fog forms and clears. We followed the same path. In a later study by the same team, the F1 score of a tree model rose from 0.75 to 0.88 when it was given smoothed data and trend information [@schutz2024].

On tabular data, tree models still often beat deep networks [@grinsztajn2022]. Whether this also holds for fog is hard to say without testing both under the same conditions. For a forecaster to trust a model, the model has to show its reasons [@mcgovern2019]. SHAP values [@lundberg2017] split a forecast into the contributions of the features, and for tree models this split can be computed exactly [@lundberg2020]. Models such as the explainable boosting machine (EBM) are built to be readable from the start [@lou2013; @nori2019].

Table @tab:lit summarizes the studies closest to this paper. The last two columns show the gap at Esenboğa: the three studies that cover the airport give neither a lead time nor a reference forecast. For AI-based visibility forecasting in general, two recent reviews can be consulted [@alves2025; @salcedo2025].

{{table:literature|page}}{#tab:lit}

# Study Area and Data

## Fog Climate of Esenboğa

Esenboğa (40.13° N, 32.99° E) lies on a plateau about 28 km northeast of the city center at an elevation of 953 m. Long winter nights, frequent high pressure and snow cover help the ground to cool, and when moisture left behind by a front is added, the conditions for fog are complete [@camalan2010; @koyuncu2022].

Fog occurs mainly in winter here (Fig. @fig:clim). Of all observations with a visibility below 1000 m, 94.6% fall between October and February. It is observed 4.3% of the time in December and 3.7% in January, and hardly ever from June to September. The foggiest hour of the day is 08 local time (2.8%) and the clearest is 15.

We compared the data set with the published climatology. For 2011–2020 we found 819.5 h, close to the 802 h given by Koyuncu et al. [@koyuncu2022] for the same period. The RVR was 350 m or less in 55.5% of the fog observations, which agrees with the finding of Çamalan et al. [@camalan2010] that most fogs fall into the CAT III range.

Half of the 537 fog episodes lasted 2 h at most, one in ten lasted 9 h or longer, and the longest went on for 35.5 h. With most episodes this short, the real question becomes when the fog starts and when it ends. Fog has also become rarer over the years: from about 130 h per year in 2005–2012, the total fell to about 50 h in 2020–2025.

![page](climatology.png){#fig:clim} Fog climate of LTAC, 2005–2026 (prevailing visibility < 1000 m). (a) Fog hours per year. The shaded part is the period 2011–2020 studied by Koyuncu et al. (b) Monthly frequency of fog in the half-hourly observations. (c) Frequency by month and local time (UTC+3).

## Reports and Official Forecasts

We used the half-hourly METARs (issued at 20 and 50 min past each hour, UTC) and the special reports (SPECI) from January 2005 to October 2026. The report texts were downloaded from the Iowa Environmental Mesonet (IEM) archive [@iem]. Some of the older records in this archive, however, are not original METARs; they were produced later from the Integrated Surface Database of NCEI, contain no RVR or TREND groups and give the visibility in steps of miles. We discarded them and filled the gaps with original texts from Ogimet [@ogimet].

Every METAR ends with the forecaster's 2-h TREND forecast (NOSIG, BECMG or TEMPO). We could not obtain the TAFs of past years reliably. Since the NOAA Aviation Weather Center [@awc] provides only the last 30 days, the comparison with the TAF is limited to the real-time period.

To read the reports we wrote a METAR/TAF decoder that follows the WMO codes [@wmo306]. It extracts the visibility, the RVR of every runway, weather, clouds, temperature and dew point, pressure and the change groups, and it also corrects frequent typing errors such as "NO SIG" or "Q1 015". In quality control, corrupt reports were removed and values outside physical limits and isolated jumps were deleted. Table @tab:data summarizes the data set.

{{table:data_summary|col}}{#tab:data}

## Time Grid and Predicted Variables

We placed the reports on a regular 30-min grid. At a grid time $t$, the state is the last report issued within $(t-29\,\mathrm{min},\,t]$. In this way SPECIs are taken into account, but no value is interpolated or carried forward. An observation exists for 99.7% of the 382 607 slots.

We defined two targets. The first is fog: a prevailing visibility below 1000 m at $t+h$ [@icao_annex3]. This definition does not look at what lowers the visibility. Of the slots with a visibility below 1000 m, 85.1% have a fog code in the report and 4.0% have snow. The second target is the ILS category according to the lowest RVR on the runways: 550 m or more (CAT I or better), 350–550 m (CAT II) and below 350 m (CAT III). Çamalan et al. [@camalan2010] used the same limits for LTAC, and they are consistent with the ICAO documents [@icao_doc9365; @icao_doc9328]. As the lower limit of CAT II is now 300 m, 350 m is a slightly cautious choice.

The RVR is reported only when the visibility or the RVR falls below 1500 m, so slots without an RVR group and with a visibility of 1500 m or more were put in the first class. In 0.06% of the low-visibility slots the RVR was missing, and the prevailing visibility was used instead.

# Method

Fig. @fig:arch shows the data flow of the study.

## Problem Definition

For every time $t$ with an observation, a model $f_h$ estimates the probability of fog $h$ hours later:

$$ p_{h}(t)=f_{h}\left(\mathbf{x}(t)\right) $$ {#eq:prob}

Here $\mathbf{x}(t)$ is the feature vector computed only from reports issued up to $t$. A warning is given if the probability exceeds the threshold $\tau_{h}$. For the ILS category we used the method of Frank and Hall [@frank2001]. The probabilities that the RVR falls below 550 m and below 350 m ($P_{550}$ and $P_{350}$) are estimated by two separate models, the class probabilities follow from their differences, and $P_{350}$ is not allowed to exceed $P_{550}$.

![page](architecture.png){#fig:arch} Data flow of the study and of the early-warning application. The application uses the decoder, quality control, features and models of the offline study, so the forecasts are the same on both sides.

## Features

The models were given 77 features (Table @tab:feat). Some describe the current state: visibility, RVR, temperature, dew point and the difference between the two, relative humidity [@alduchov1996], wind, pressure and clouds. Weather phenomena such as fog, mist, snow and rain were added as separate indicators. The tendency features give the change over the last 1, 3 and 6 h.

The memory terms look further back. They include how much the air has cooled since the maximum temperature of the last 12 h, how often fog, precipitation and snow were seen in the previous 6–72 h, and the time since the last fog. Calendar and sun terms form the last group. The solar elevation and the time to sunrise [@spencer1971] were computed for both $t$ and $t+h$. Where the sun will be in a few hours is already known now, so this does not leak information from the future.

{{table:features|col}}{#tab:feat}

## Models

The thirteen models belong to six families. All of them used the same data, split, calibration and threshold rule.

*Linear and analog models:* Logistic regression (LR) [@cox1958] is the simplest model. The analog forecast [@hansen2007; @delle2013] finds the $k$ situations in the archive that most resemble the present one and looks at what share of them had fog $h$ hours later. Similarity was measured by the Euclidean distance over 13 variables, including the solar elevation.

*Trees and EBM:* We used a random forest (RF) [@breiman2001] and three gradient boosting libraries: XGBoost [@chen2016], LightGBM [@ke2017] and CatBoost [@prokhorenkova2018]. For the boosting models, the hyperparameters were searched with 30 trials in Optuna [@akiba2019]. The EBM learns a separate curve for each feature and, in addition, 10 or 20 of the strongest pairwise interactions. Its forecast is the sum of these parts and can be read directly.

*Neural networks:* The multilayer perceptron (MLP) takes the same 77 features as the other models. The LSTM [@hochreiter1997], GRU [@cho2014], temporal convolutional network (TCN) [@bai2018] and Transformer [@vaswani2017] read the last 12 h as a sequence (24 steps, 22 variables and an observation mask). The summary of the sequence is combined with memory and sun terms, and the network learns nine tasks together, three targets at three lead times. Training used cross-entropy with a weighted positive class and AdamW [@loshchilov2019], and it was stopped when the validation PR-AUC no longer improved.

*Ensemble:* The last model is a weighted average of the calibrated probabilities of the others. At each step, greedy selection [@caruana2004] adds the model that improves the validation score most, and a model can be chosen more than once.

The code was written in Python with scikit-learn [@pedregosa2011] and PyTorch [@paszke2019]. The selected settings are in the Appendix.

## Class Imbalance and Calibration

Fog makes up only 1.0% of the observations, and an RVR below 350 m only 0.6%. A common remedy for such rare events is to balance the training data [@he2009]. We tested whether this helps on LR and LightGBM with four options: leaving the data as they are, class weights, SMOTE [@chawla2002] and random undersampling.

Weighting and resampling distort the probabilities, so every model was calibrated after training. Whether to use no calibration, Platt scaling [@platt1999] or isotonic regression [@zadrozny2002] was decided by the Brier score in a cross-validation that leaves one season out [@niculescu2005]. The warning threshold $\tau_{h}$ is the value that maximizes the CSI on the validation set.

## Training, Validation and Test

We split the data in time order (Table @tab:split). Records up to the summer of 2019 were used for training, the following three seasons for choosing the settings, and the seasons 2022/23–2025/26 for measuring the results. Everything after July 2026 was kept for the operational evaluation. A random split would be misleading here, because consecutive half hours of the same fog are nearly identical, and if one goes to training and the other to testing, the model appears to forecast an episode that it has memorized [@kaufman2012; @vorndran2022].

The test seasons were not used in any decision on hyperparameters, calibration or thresholds. We also wrote two automatic tests against leakage: the first checks that the features do not change when all reports after $t$ are deleted, the second that the target does not reuse the observation at $t$.

{{table:splits|col}}{#tab:split}

## Reference Forecasts

*Persistence* forecasts for $t+h$ whatever is observed at $t$.

The *forecaster's rule* is a simple rule for radiation fog that can be applied by hand: fog is expected if the dew-point depression and the wind are below certain values. We chose the thresholds from 80 combinations on the validation seasons. According to the best rule, fog should be expected if the valid time is at night, the depression is at most 0.5 °C and the wind at most 3 kt, or if there is already fog.

*Climatology* is the frequency of fog in that month and hour during the training period, and it is the zero point of the Brier skill score.

For *TREND and TAF* we took the latest forecast in force at $t$. The forecaster and the model are thus judged on information up to the same moment. Because these forecasts contain change groups, it is not always possible to read a single visibility value from them [@mahringer2008], and two readings were made. The *prevailing* reading takes the main conditions, the FM groups and completed BECMG changes, while the *worst-case* reading also considers the lower limit of BECMG changes in progress and of TEMPO and PROB30/40 groups. Since the TREND covers 2 h, it was used only for $h \le 2$.

## Scores

With $a$ hits, $b$ false alarms, $c$ misses and $d$ correct rejections, the categorical scores are [@jolliffe2012; @wilks2019]:

$$ \mathrm{POD}=\frac{a}{a+c},\quad \mathrm{FAR}=\frac{b}{a+b},\quad \mathrm{CSI}=\frac{a}{a+b+c} $$ {#eq:pod}

$$ \mathrm{HSS}=\frac{2(ad-bc)}{(a+c)(c+d)+(a+b)(b+d)} $$ {#eq:hss}

Our main score is the CSI, because it ignores the tens of thousands of easy slots without fog. The Heidke skill score (HSS) measures success relative to chance [@heidke1926; @doswell1990]. For the probabilities we used the area under the precision–recall curve (PR-AUC) [@saito2015; @davis2006], the ROC area and the Brier score [@brier1950; @murphy1973]:

$$ \mathrm{BS}=\frac{1}{N}\sum_{i=1}^{N}(p_{i}-o_{i})^{2},\qquad \mathrm{BSS}=1-\frac{\mathrm{BS}}{\mathrm{BS}_{\mathrm{clim}}} $$ {#eq:bs}

The ILS categories are ordered and were evaluated with the ranked probability score [@epstein1969]:

$$ \mathrm{RPS}=\frac{1}{K-1}\sum_{k=1}^{K}\left(F_{k}-O_{k}\right)^{2} $$ {#eq:rps}

Here $F_{k}$ and $O_{k}$ are the cumulative distributions of forecast and observation ($K=3$). RPSS denotes the skill of the RPS relative to climatology. For the mean rank of the models we also used the SEDI [@ferro2011], a score proposed for rare events.

What a forecast is worth to a user was measured with the cost–loss model [@richardson2000]. If taking action costs $C$ and being caught unprepared costs $L$, the user acts when the probability exceeds $\alpha=C/L$. The relative economic value $V$ is 0 for a user who relies on climatology and 1 for a perfect forecast.

Half-hourly observations are not independent, so confidence intervals were computed by resampling whole days [@kunsch1989; @wilks1997]. The difference between two forecasts was tested in pairs on the same days (2000 resamples for CSI and HSS, 300 for PR-AUC and BSS). In the comparison of the thirteen models, each was compared with the best model of its lead time in 1000 resamples, and the p values were corrected with the Holm method [@holm1979].

## SHAP

We explained the LightGBM models with TreeSHAP [@lundberg2020]. The method writes the log-odds output of the model as the sum of the contributions of the features [@lundberg2017]:

$$ g(\mathbf{x})=\phi_{0}+\sum_{j=1}^{M}\phi_{j} $$ {#eq:shap}

$\phi_{0}$ is the mean output and $\phi_{j}$ is the Shapley value of feature $j$ [@shapley1953]. Overall importance was computed over all fog cases of the test seasons and 6000 randomly chosen cases without fog.

## Early-Warning Application

The LightGBM models were put into use in a web application (Fig. @fig:app). It downloads the METARs of the last 7 days from NOAA, or from IEM if NOAA cannot be reached, then runs the same code as the offline study and publishes the fog probability for 1–6 h, the ILS category for 1, 3 and 6 h and the factors that affect the forecast most. The alert is red if there is fog or if the 1–2-h probability exceeds its threshold. It is orange if only the 3–6-h forecasts exceed their thresholds, and yellow (watch) if any probability exceeds half of its threshold.

![col](app_screenshot.png){#fig:app} The early-warning application. Left: a summary of the situation, a runway scene drawn from the observed visibility and the probabilities for the next 6 h. Right: the factors behind the selected hour and the ILS category.

A public copy runs every half hour on GitHub Actions and is published at https://atasakik.github.io/esenboga-fog-nowcasting/. Timing was a problem on the first day: GitHub's own scheduler ran only twice in eleven hours, so we connected the runs to an external scheduler. The routine reports reach the data service 8–17 min after the observation, and the runs were therefore set to 10 and 40 min past each hour. If a time is still skipped, the next run computes it afterwards using only the reports up to that time; these forecasts are marked separately and are not included in the real-time scores.

# Results

## Overall Performance

The test seasons contain 70 037 forecast times and 446 fog slots. Both the ensemble and LightGBM caught 368 of these slots 1 h ahead and gave 59 false alarms. Persistence caught 352 slots with 94 false alarms. In terms of the CSI this is 0.729 against 0.652 (Table @tab:main).

As the lead time grows, persistence weakens much faster than the models (Fig. @fig:lead). At 3 h the best CSI is 0.472 (LSTM), against 0.321 for persistence. At 6 h the ensemble caught 240 slots and persistence 102, with CSI values of 0.341 and 0.129. At this lead time, however, slightly more than half of the ensemble's warnings were false (FAR 0.517). The CSI gain of LightGBM over persistence is 12% at 1 h, 45% at 3 h and 130% at 6 h.

![col](leadtime.png){#fig:lead} CSI and HSS of LightGBM and persistence by lead time on the test seasons, with the METAR TREND at 1 h. Shading: 95% bootstrap intervals computed at 1, 3 and 6 h and interpolated in between.

The ROC area is above 0.96 for every model. This figure is deceptive because it also counts the many easy slots without fog, and the precision–recall curves in Fig. @fig:pr are more informative. At 1 h the curves almost coincide, except for the analog forecast, while at 6 h the LSTM and the ensemble clearly separate from the rest. The Brier skill score gives a similar result. Persistence is even worse than climatology at 3 and 6 h, but all models are still positive at 6 h (0.13 for the analog forecast, 0.25–0.32 for the others).

{{table:main_results|page}}{#tab:main}

![page](pr_curves.png){#fig:pr} Precision–recall curves of the best model of each family on the test seasons (PR-AUC in brackets). Markers show the reference forecasts, which give no probability.

We checked with a day-block bootstrap whether the differences are reliable (Table @tab:ci). The CSI advantage of the ensemble over persistence is 0.077 [0.054, 0.103] at 1 h, 0.136 [0.099, 0.173] at 3 h and 0.213 [0.143, 0.282] at 6 h. Twelve of the thirteen models are significantly better than persistence at all three lead times. The only exception is the analog forecast at 1 h: 0.019 [−0.003, 0.041]. Nor does the result depend on a single year (Table @tab:season). All models beat persistence in every season, except that the analog forecast fell slightly behind at 1 h in 2025/26.

{{table:bootstrap_ci|col}}{#tab:ci}

{{table:per_season|col}}{#tab:season}

## Comparison of the Thirteen Models

No model comes first at every lead time (Table @tab:bench). At 1 h the ensemble, the tree models and the EBM lead, and the CSI of the EBM (0.728) is only 0.001 below the best value. The PR-AUC of the ensemble is significantly higher than that of all neural networks, CatBoost, LR and the analog forecast (Holm-corrected p < 0.05). Its difference from the random forest, XGBoost, LightGBM and the EBM is not significant.

At 3 and 6 h the GRU has the highest PR-AUC (0.685 and 0.517), and at 3 h the LSTM has the highest CSI. Four seasons of data are not enough to prove this advantage, however. The models that are significantly worse than the GRU at these lead times are the analog forecast and, at 3 h only, the MLP and the Transformer. In the mean rank over five scores and three lead times the ensemble is first (2.3), LightGBM second (3.9) and the LSTM third (4.5). LR comes eleventh, and yet it beats persistence, the TREND and the forecaster's rule at every lead time.

{{table:benchmark|page}}{#tab:bench}

The members of the ensemble change with the lead time. XGBoost, LSTM, CatBoost and GRU were chosen at 1 h, and GRU, XGBoost, Transformer and CatBoost at 6 h, while seven members from four families entered at 3 h. Models of different kinds err in different places, which makes their average more consistent than any single model.

The forecaster's rule caught 380 of the 446 slots at 1 h (POD 0.85) but needed 556 false alarms to do so. Its CSI is below that of persistence at 1 and 3 h (0.38 and 0.27), and at 6 h it beats persistence by a small margin with 0.15.

Fig. @fig:value shows what these scores mean for a user. For a user whose protective action is cheap ($\alpha$ = 0.05), the value of the ensemble is 0.89, 0.77 and 0.70 at 1, 3 and 6 h. For persistence it is 0.78, 0.46 and 0.19, and for the TREND at 1 h it is 0.74. At $\alpha$ = 0.2 the ensemble stays at 0.81, 0.55 and 0.39, while persistence falls to 0.36 at 3 h and 0.04 at 6 h. With a model that gives probabilities, each user can choose a threshold, which a yes–no forecast does not allow.

![page](economic_value.png){#fig:value} Relative economic value of the best model of each family and of the reference forecasts. The horizontal axis is the user's cost–loss ratio. For probability forecasts, action is taken if $p \ge \alpha$.

Training times are short: 3 s for LightGBM, 5 s for LR and 275 s for the EBM (Table @tab:cost). What really separates the models is how well they can be explained. LR and the EBM explain their own forecasts directly, tree models can be explained exactly with TreeSHAP, and neural networks and the ensemble need approximate methods. For the 1-h forecast, choosing the EBM, a readable model, costs almost nothing. The price rises with the lead time: in PR-AUC the GRU is ahead of the EBM by 0.05 at 3 h and 0.08 at 6 h.

{{table:cost|col}}{#tab:cost}

## Comparison with the TREND

At 1 h the TREND at the end of the METAR does not beat persistence. Its prevailing reading has a CSI of 0.623 and its worst-case reading 0.622, against 0.652 for persistence (Table @tab:trend). LightGBM is ahead of the TREND by 0.106 [0.073, 0.138] in CSI and by 0.076 [0.052, 0.103] in HSS, and both differences are significant.

The reason becomes clear when we look at the times when the weather changes. In 94 slots of the test seasons there was no fog but fog one hour later, and in another 94 slots the existing fog cleared within an hour (one episode can count in two consecutive slots). The prevailing reading of the TREND announced none of the fogs that formed, and the worst-case reading announced 9. Of those that cleared, it saw 10. In the same slots LightGBM forecast 22 formations and 46 clearings. Persistence cannot forecast either by definition. The CSI difference at 1 h looks small, then, because in most slots the weather does not change at all.

{{table:trend|col}}{#tab:trend}

## Onset and Clearing of Fog

If an onset is defined as fog that forms after at least 2 h without fog, the test seasons contain 48 onsets and 44 clearings (Fig. @fig:onset). The models see the clearing well. At 1 h the EBM forecast 41% of the clearings and LightGBM 34%. At 6 h the LSTM and the EBM reached 77%, but since most episodes last less than six hours, persistence also gets 68% at this lead time.

The onset is the weakest point of this study. At the warning threshold, the best result among the models in the figure is that of the ensemble, which forecast 11 of the 48 onsets (23%) 6 h ahead. The watch level, which halves the threshold, helps a little: LightGBM flags 25%, 21% and 38% of the onsets 1, 3 and 6 h ahead. In return the CSI drops from 0.729 to 0.692, from 0.467 to 0.435 and from 0.297 to 0.271.

![col](onset_dissipation.png){#fig:onset} Share of the fog onsets (left) and clearings (right) in the test seasons that were forecast correctly at the warning threshold.

## ILS Category

All models are better than climatology in the ordinal RVR forecast (Table @tab:rvr). The RPSS of the ensemble is 0.642, 0.433 and 0.284 at 1, 3 and 6 h, while persistence goes from 0.427 down to −0.166 and −0.695. Under CAT III conditions (RVR < 350 m) the best CSI is that of LightGBM at 1 h (0.578) and of the ensemble at 3 h (0.381). The values for persistence are 0.521 and 0.225.

Most errors are in the middle class. One hour ahead, LightGBM put 229 of the 302 CAT III slots (76%) in the right class, but only 45 of the 152 CAT II slots. This is expected, because 350–550 m is a narrow transition range.

{{table:rvr|col}}{#tab:rvr}

## Imbalance and Calibration

Balancing the data did not bring the expected gain (Table @tab:imb). For LR the validation PR-AUC fell from 0.759 to 0.720–0.747, and the small gains seen for LightGBM were not consistent in the test seasons. The raw probabilities were badly distorted: class weights raised the Brier score of LR from 0.0026 to 0.0261, a tenfold increase. Calibration repairs most of this damage. Training on untouched data and calibrating afterwards gave results as good as the other options, so this was chosen for all models.

{{table:imbalance|col}}{#tab:imb}

![col](reliability.png){#fig:rel} Reliability diagram of the ensemble (solid) and LightGBM (dashed) on the test seasons. Bins with fewer than 15 forecasts are not shown.

The calibrated probabilities are close to the observed frequencies (Fig. @fig:rel). Fog was only half as frequent in the test seasons as in the training period (0.64% against 1.24%), so this could not be taken for granted. It helped that the frequency in the validation seasons used for calibration (0.59%) is close to that of the test seasons.

## Explainability

When the model forecasts 1 h ahead, it looks mostly at the present. The current-state group, which includes relative humidity, visibility and dew-point depression, takes 78% of the total SHAP contribution (Fig. @fig:groups). At 6 h this share falls to 41%, while calendar and sun terms rise from 6% to 28% and memory terms from 6% to 21%.

![col](shap_groups.png){#fig:groups} Distribution of the total mean absolute SHAP value over the feature groups.

In the 6-h model the most influential features are the highest relative humidity of the last 6 h, the current relative humidity, the dew-point depression and the temperature (Fig. @fig:bee). Moist air, low temperature and a long night push the forecast towards fog. If the valid time is after sunrise, the probability falls.

![col](shap_beeswarm_6h.png){#fig:bee} SHAP values of the twelve most important features of the 6-h model. Color shows the percentile rank of the feature value.

The dependence plots (Fig. @fig:dep) agree with the known conditions for radiation fog [@gultepe2007]. A dew-point depression of 2 °C or less raises the log-odds by up to 1.4, and beyond 4 °C it lowers them. Wind of 3 kt or less favors fog, while wind of 4–10 kt suppresses it by mixing the air. If the relative humidity exceeded 93% in the last 6 h, the probability rises clearly. Once the sun is about 15° above the horizon, the contribution turns negative.

![page](shap_dependence.png){#fig:dep} SHAP dependence of the 3-h model on the dew-point depression, the wind speed, the solar elevation at the valid time and the highest relative humidity of the last 6 h. Color shows the interacting variable.

## Example: 17–18 December 2022

Fog formed twice in this episode (Fig. @fig:case). The first lasted until about 10 UTC on 17 December. It cleared in the afternoon, the fog returned at 16:50 UTC and stayed until 03:50 UTC on 18 December. The RVR was mostly between 200 and 400 m during this time.

At 16:20 UTC, half an hour before the fog returned, the visibility was 1200 m and the 3-h model expected fog with a probability of 0.82 (threshold 0.33). SHAP shows where this forecast comes from (Fig. @fig:local): the falling minimum visibility contributed +1.74, the RVR of 650 m +0.96, and the dew-point depression of 1 °C and the relative humidity of 93% +0.88 each. No forecast, however, saw 3 or 6 h ahead that the fog would arrive at 16:50. Once the fog had formed, the 3- and 6-h forecasts correctly said that it would last through the night, but they were late with the clearing in the morning.

![page](case_study.png){#fig:case} Observed visibility and RVR at LTAC on 17–18 December 2022 and the LightGBM fog probabilities issued 1, 3 and 6 h before each valid time.

![col](shap_waterfall.png){#fig:local} SHAP explanation of the 3-h forecast issued at 16:20 UTC on 17 December 2022 (visibility 1200 m, fog formed 30 min later).

## Real-Time Results

The live system was checked in two ways. When the archive of July–October 2026 was replayed with the code of the web application, 5 727–5 737 forecasts were produced per lead time; there was no fog in this period and the system gave no warning. Then the features were recomputed from scratch at 40 random times in the way the live system does it, and the largest difference from the batch computation was 0.0 in 240 comparisons.

The real-time record used here starts on 29 October 2026 and was frozen on 15 December 2026 at 00 UTC (46.3 days). Of the 2 224 forecast times, 2 167 were computed on time and 54 afterwards, and 3 were lost. On GitHub Actions 2 162 runs succeeded and 5 were cut short by platform errors.

In this period the visibility was below 1000 m in 39 half-hourly observations. They belong to five episodes (Table @tab:episodes, Fig. @fig:live): four fogs and one snowfall. In three of the fogs the RVR fell to 225–275 m, which requires CAT III.

{{table:live_episodes|col}}{#tab:episodes}

Table @tab:live gives the results of 12 985 real-time forecasts. From 2 h onwards LightGBM has a higher CSI than persistence: 0.34 against 0.26 at 3 h and 0.16 against 0.05 at 6 h. With five episodes, however, none of these differences is statistically significant. The only significant difference is the one from the TREND at 2 h (0.24 [0.01, 0.50]). At this lead time the TREND caught only 9 of the 39 observations.

At 1 h the model fell behind: 0.47 for LightGBM, 0.54 for the TREND and 0.56 for persistence. Most of the gap comes from the snowfall on 11 December (episode 4). Snow lowered the visibility to 700–900 m for 4 h. Since the model had learned radiation fog, its probability stayed below 0.23 and it missed all eight observations, while persistence caught six. Without this episode and the 2 h around it, the 1-h CSI is 0.56 for the model and 0.55 for persistence, and at the other lead times the model leads (0.50 against 0.38 at 2 h, 0.39 against 0.29 at 3 h and 0.17 against 0.07 at 6 h).

{{table:live|col}}{#tab:live}

A warning was given before the onset of three of the five episodes, the earliest 6 h ahead. Four episodes were flagged at the watch level. The longest CAT III fog (episode 2) came without warning: the visibility had dropped from 2500 to 400 m in 30 min, and all we had was a watch from 5 h before. So the weakness seen in the test seasons showed up in the live record as well. Once the fog had formed, the model followed it well and forecast 23 of the 24 observations of episodes 2 and 5 one hour ahead. The scores are still lower than in the test seasons (LightGBM 0.47, 0.34 and 0.16 at 1, 3 and 6 h, against 0.73, 0.47 and 0.30 in the test).

![page](live_season.png){#fig:live} Real-time record, 29 October–14 December 2026 (UTC). (a) Observed visibility, RVR when reported (dots) and the five numbered episodes. The dashed line is 1000 m. (b), (c) Episode 2 and episodes 4 and 5: visibility and RVR at the top, and at the bottom the probabilities issued 1, 3 and 6 h before each hour. Filled markers show warnings (p ≥ τ), gray areas a visibility below 1000 m.

A comparison with the TAF was possible in two 30-day windows. In the first (29 September–30 October 2026, about 1 420 forecasts per lead time) there was no fog, and neither the TAF nor the model expected any. The second window (15 November–14 December) contains 17 low-visibility observations (Table @tab:taf). Here the worst-case reading of the TAF does well. It caught all 17 observations at 1 h, although 55% of its warnings were false (CSI 0.45). It also has the highest CSI at 3 and 6 h (0.30 and 0.18). At 1 h the highest value is again that of persistence (0.55). LightGBM reached only 0.33, 0.23 and 0.04 at 1, 3 and 6 h, and the prevailing reading of the TAF caught just two observations (CSI 0.09 at 1 h).

About half of these observations belong to the snowfall. The forecasters had announced the snow almost a day ahead, starting with the TAF of 10:40 UTC on 10 December (TEMPO 500–1200 m in snow). A model that uses no numerical weather prediction cannot see this. For the fog of 12 December, too, 500 m with a probability of 40% had been given from 10:40 UTC on 11 December.

{{table:taf|col}}{#tab:taf}

# Discussion

Let us return to the three questions of the introduction. From the airport's own reports alone, fog can be forecast well 1 h ahead, moderately 3 h ahead, and 6 h ahead weakly but still much better than by persistence. The hard part is the start of the fog, not its duration. A METAR from a single point does not show moisture arriving from the surroundings or an inversion a few hundred meters above the ground, so numerical model, satellite or ceilometer data should help most in forecasting the onset [@herman2016; @kamangir2021].

The answer to the second question depends on which official forecast is meant. At 1 h the TREND behaves almost like persistence; it hardly ever says that fog will form and seldom that it will clear. Even simple statistical support could give the forecaster something here. The TAF is different, because the forecaster also looks at numerical models and could see a large-scale event such as the snow almost a day ahead. Dietz et al. [@dietz2019b] had shown for Vienna as well that numerical prediction takes over from observations as the lead time grows. Our model should therefore be used next to the TAF, for the timing of the next few hours.

Which model is chosen makes comparatively little difference. Any model is much further from persistence than the good models are from each other. Tree models lead at 1 h, which agrees with what is known about tabular data [@grinsztajn2022]. At 3–6 h the recurrent networks move ahead, perhaps because the course of the last 12 h carries more information at these lead times. The ensemble gave the most consistent results, but it requires training twelve models. This is why the web application uses LightGBM: it is second overall, trains in seconds, and each of its forecasts can be explained exactly.

Our results cannot be compared directly with the earlier studies on Esenboğa. Two of them computed the visibility itself, and the third classified fog without stating a lead time. There is still one thing in common. The network of Oğuz and Pekin [@oguz2019] became clearly worse in the years it had not seen. Our real-time scores were also below the test scores. A test set taken from the training years does not reveal such a loss.

As for the limits of the study, only one airport was examined, and whether the models can be moved to other airports was not tested [@cerda2025]. The comparison with the TAF rests on two months of data, and only one of them contains low visibility. There are five episodes in the real-time record. Our target counts every low visibility regardless of its cause, yet the models mostly learned radiation fog; snow needs additional features of its own, perhaps even a separate target. Four test seasons are few for ranking models that are close to each other, and tabular foundation models [@hollmann2025], which cannot use 250 000 training examples without subsampling, were not tried either. Finally, because fog has become rarer over 21 years, the models will have to be retrained from time to time.

# Conclusion

In this paper fog and low visibility at Esenboğa Airport were forecast 1, 3 and 6 h ahead with 21.8 years of METAR/SPECI reports. Over the four test seasons all thirteen models scored higher than persistence, and the difference is statistically significant except for the analog forecast at 1 h. The ensemble came first overall and LightGBM second. At 1 h LightGBM also beat the official TREND forecast by 0.106 in CSI.

In the first 46 days of real-time operation the system covered 99.9% of the forecast times and warned ahead of three of the five episodes. It did better than persistence from 2 h onwards, but more episodes are needed to say whether this advantage is significant. The snowfall it missed and the fog that came without warning have also set the next steps. Numerical weather prediction will be added to the model, snow will be handled separately, and the record will be continued to the end of the season and compared with the TAF again.

# Appendix {-}

Table @tab:hp lists the selected hyperparameters. The data set, the decoder, the training and evaluation scripts, the trained models, the figures in Turkish and English and the web application can be found at https://github.com/AtaSakik/esenboga-fog-nowcasting.

{{table:hyperparams|col}}{#tab:hp}

# Acknowledgment {-}

I thank the Iowa Environmental Mesonet, Ogimet and the NOAA Aviation Weather Center for opening their archives to everyone, and the instructor of the YMH453 Machine Learning course for the support given during the project.

# References {-}
