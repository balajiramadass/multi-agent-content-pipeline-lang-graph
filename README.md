---
config:
  flowchart:
    curve: linear
---
graph TD;
        __start__([<p>__start__</p>]):::first
        researcher(researcher)
        writer(writer)
        editor(editor)
        finalize(finalize)
        __end__([<p>__end__</p>]):::last
        __start__ --> researcher;
        editor -.-> finalize;
        editor -.-> writer;
        researcher --> writer;
        writer --> editor;
        finalize --> __end__;
        classDef default fill:#f2f0ff,line-height:1.2
        classDef first fill-opacity:0
        classDef last fill:#bfb6fc