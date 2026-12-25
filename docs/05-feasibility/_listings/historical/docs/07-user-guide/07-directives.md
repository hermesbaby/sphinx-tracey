# Directives

```markdown
:::{trace-next-id}
:::

:::{trace-index}
:types: requirement, testcase
:::

:::{trace-list}
:types: requirement
:exclude-within: CHAPTER-RETIRED
:::

:::{trace-matrix}
:source: requirement
:target: testcase
:relationship: verifies
:direction: incoming
:::
```

Generated views link to definitions but never add authored relationships. Matrix coverage is the presence of declared edges, not successful tests.
