export default {
  "controls": [
    {
      "name": "traffic",
      "label": "Traffic pattern",
      "value": "full",
      "options": [
        [
          "full",
          "Saturated requests"
        ],
        [
          "bursty",
          "Bursty producers"
        ]
      ]
    },
    {
      "name": "cycles",
      "label": "Cycles",
      "value": 40,
      "min": 20,
      "max": 100
    }
  ],
  "view": "split",
  "chart": "columns",
  "download": "bus-grants"
};
