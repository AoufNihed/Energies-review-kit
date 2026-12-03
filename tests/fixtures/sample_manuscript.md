Adaptive Distance Protection for Inverter-Dominated Distribution Networks

Abstract: Background: Inverter-based resources (IBRs) change fault currents. We propose a novel adaptive relay that reaches 100% selectivity. Results show a 37.5% reduction in tripping time and 2,5 ms jitter on the IEEE 34-bus feeder.

Keywords: distance protection, inverter-based resources, IEC 61850

1. Introduction

Distributed generation (DG) is growing quickly [1]. Fault detection with PMU data was studied in [3], and traditional relays were reviewed in [2]. GOOSE messages carry trip signals between IEDs. The IEDs are configured with SCL files. In the realm of protection, it is worth noting that this plays a pivotal role, and we delve into the problem to underscore the importance of selectivity.

2. Materials and Methods

The model was built in MATLAB/Simulink R2023b and PSCAD. A cable of 500 ft feeds a load of 120000 W. Results are shown in Figure 2 and Figure 1. Questionnaires were not used.

3. Results

Tripping time fell by 37.5% compared with [2]. Accuracy reached 100% (data not shown).

Figure 1. Test feeder. Adapted from [2].
Figure 2. Relay response.

4. Discussion

Compared with previous studies [1,2], the relay is faster. A limitation is that only balanced faults were tested.

5. Conclusions

The relay works.

Author Contributions: Conceptualization, A.B.; methodology, A.B. and C.D.; software, C.D.; writing—original draft preparation, A.B. All authors have read and agreed to the published version of the manuscript.

Funding: This research was funded by the National Research Agency, grant number ANR-22-CE05-0012.

Data Availability Statement: The data are available from the corresponding author on request.

Acknowledgments: The authors used ChatGPT to improve the language.

Conflicts of Interest: The authors declare no conflicts of interest.

References

1. Smith, J.; Lee, K. Protection of inverter-based microgrids. Energies 2023, 16, 1234. https://doi.org/10.3390/en16031234
2. Doe, A. Classical distance relays. IEEE Trans. Power Deliv. 2012, 27, 100–110.
3. Roe, B. PMU-based fault detection. Electr. Power Syst. Res. 2021, 190, 106789.
4. Unused, U. Never cited paper. Energies 2019, 12, 1.
