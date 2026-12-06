window.PROJECT = {
  duration: 8,
  width: 1080,
  height: 1920,
  sourceVideo: "source.mp4",
  title: "YOUR HOOK",
  subtitle: "Replace this project configuration",
  scenes: [
    { start: 0, end: 2, type: "opening", title: "YOUR HOOK", keyword: "HOOK" },
    { start: 2, end: 4, type: "diagram", title: "EXPLAIN THE MECHANISM", keyword: "MECHANISM" },
    { start: 4, end: 6, type: "full", title: "KEYWORD / FULL FRAME", keyword: "KEYWORD" },
    { start: 6, end: 8, type: "comment", title: "YOUR QUESTION?", keyword: "QUESTION" }
  ],
  captions: [
    { start: 0.5, end: 2, text: "Your first spoken line", keyword: "first" },
    { start: 2, end: 4, text: "Explain the mechanism", keyword: "mechanism" },
    { start: 4, end: 6, text: "Show full frame on the keyword", keyword: "keyword" },
    { start: 6, end: 8, text: "End with a question", keyword: "question" }
  ]
};
