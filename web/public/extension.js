// Generated from product/validation/extension/results.json by views.py.
export default {
  "title": "How much does waiting for the Q3 filing change the replay?",
  "answer": "By November 5, 6 of 14 Berkshire filings were pending. Mean pace error was 94.15 bp versus 95.13 for carry, compared with 13.54 versus 32.93 by November 10.",
  "metric": "Mean absolute error for the pace rule (bp of Q3 shares)",
  "unit": " bp",
  "digits": 2,
  "method": "We matched 30 SEC records to Berkshire share counts and tested five fixed 4 pm Eastern cutoffs in 2012 to 2025. The replay uses EDGAR acceptance time and filing date. Each rule carries the prior December balance until Q3 enters the two-report series. A second run adds a 24-hour delay.",
  "boundary": "EDGAR timestamps describe one filing channel. An issuer may release figures earlier. The replay omits Q1 and Q2 and makes no investment recommendation.",
  "source": "SEC EDGAR, Berkshire Hathaway 10-Q and 10-K filings",
  "sourceUrl": "https://www.sec.gov/edgar/browse/?CIK=1067983",
  "key": "fin",
  "tag": "30 filings",
  "teaser": "Six of 14 filings were pending on November 5. What changed by November 10?",
  "action": "Replay cutoffs",
  "filter": "Measure",
  "code": "https://github.com/limingrui679-design/finreplay-os/tree/main/product/validation/extension",
  "views": [
    {
      "name": "Current pace",
      "note": "Use reports available by 4 pm Eastern. Lower absolute error is better.",
      "rows": [
        [
          "November 1",
          101.750315,
          "0/14 Q3 reports available. Carry error 101.75 bp."
        ],
        [
          "November 3",
          102.305065,
          "3/14 Q3 reports available. Carry error 102.05 bp."
        ],
        [
          "November 5",
          94.151024,
          "8/14 Q3 reports available. Carry error 95.13 bp."
        ],
        [
          "November 7",
          77.909769,
          "11/14 Q3 reports available. Carry error 82.38 bp."
        ],
        [
          "November 10",
          13.541662,
          "14/14 Q3 reports available. Carry error 32.93 bp."
        ]
      ],
      "metric": "Mean absolute error for the pace rule (bp of Q3 shares)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 1 · As filed",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025.",
      "rows": [
        [
          "Carry last",
          101.750315,
          "Median absolute error 23.26 bp."
        ],
        [
          "Current pace",
          101.750315,
          "Median absolute error 23.26 bp."
        ],
        [
          "Prior Q4 move",
          101.750315,
          "Median absolute error 23.26 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 3 · As filed",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024.",
      "rows": [
        [
          "Carry last",
          102.046295,
          "Median absolute error 23.26 bp."
        ],
        [
          "Current pace",
          102.305065,
          "Median absolute error 23.26 bp."
        ],
        [
          "Prior Q4 move",
          106.304509,
          "Median absolute error 39.44 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 5 · As filed",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2014, 2015, 2020, 2021, 2022, 2023.",
      "rows": [
        [
          "Carry last",
          95.130495,
          "Median absolute error 7.26 bp."
        ],
        [
          "Current pace",
          94.151024,
          "Median absolute error 9.84 bp."
        ],
        [
          "Prior Q4 move",
          100.873942,
          "Median absolute error 32.88 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 7 · As filed",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2014, 2020, 2021.",
      "rows": [
        [
          "Carry last",
          82.379447,
          "Median absolute error 7.26 bp."
        ],
        [
          "Current pace",
          77.909769,
          "Median absolute error 5.66 bp."
        ],
        [
          "Prior Q4 move",
          88.717739,
          "Median absolute error 24.05 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 10 · As filed",
      "note": "Before Q3 arrives, each rule carries the prior December balance. All fourteen Q3 reports were available at this cutoff.",
      "rows": [
        [
          "Carry last",
          32.929948,
          "Median absolute error 6.22 bp."
        ],
        [
          "Current pace",
          13.541662,
          "Median absolute error 3.94 bp."
        ],
        [
          "Prior Q4 move",
          33.932947,
          "Median absolute error 24.05 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 1 · 24h lag",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2012, 2013, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025.",
      "rows": [
        [
          "Carry last",
          101.750315,
          "Median absolute error 23.26 bp."
        ],
        [
          "Current pace",
          101.750315,
          "Median absolute error 23.26 bp."
        ],
        [
          "Prior Q4 move",
          101.750315,
          "Median absolute error 23.26 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 3 · 24h lag",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2012, 2014, 2015, 2016, 2017, 2018, 2019, 2020, 2021, 2022, 2023, 2024, 2025.",
      "rows": [
        [
          "Carry last",
          101.362683,
          "Median absolute error 23.26 bp."
        ],
        [
          "Current pace",
          101.391919,
          "Median absolute error 23.26 bp."
        ],
        [
          "Prior Q4 move",
          105.465611,
          "Median absolute error 35.71 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 5 · 24h lag",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2014, 2015, 2016, 2018, 2020, 2021, 2022, 2023.",
      "rows": [
        [
          "Carry last",
          96.528623,
          "Median absolute error 15.11 bp."
        ],
        [
          "Current pace",
          96.019975,
          "Median absolute error 17.87 bp."
        ],
        [
          "Prior Q4 move",
          102.232064,
          "Median absolute error 32.88 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 7 · 24h lag",
      "note": "Before Q3 arrives, each rule carries the prior December balance. Years awaiting Q3 at this cutoff include 2014, 2015, 2020, 2021, 2022.",
      "rows": [
        [
          "Carry last",
          88.120133,
          "Median absolute error 7.26 bp."
        ],
        [
          "Current pace",
          85.487454,
          "Median absolute error 5.66 bp."
        ],
        [
          "Prior Q4 move",
          92.966448,
          "Median absolute error 24.05 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    },
    {
      "name": "Nov 10 · 24h lag",
      "note": "Before Q3 arrives, each rule carries the prior December balance. All fourteen Q3 reports were available at this cutoff.",
      "rows": [
        [
          "Carry last",
          32.929948,
          "Median absolute error 6.22 bp."
        ],
        [
          "Current pace",
          13.541662,
          "Median absolute error 3.94 bp."
        ],
        [
          "Prior Q4 move",
          33.932947,
          "Median absolute error 24.05 bp."
        ]
      ],
      "metric": "Mean absolute error (basis points)",
      "unit": " bp",
      "digits": 2
    }
  ]
};
