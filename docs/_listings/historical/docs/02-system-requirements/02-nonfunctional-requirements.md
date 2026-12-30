# Nonfunctional requirements

## !TR-NFR-001! Compatibility

The extension shall operate with documented supported versions of Sphinx and MyST-Parser; publish a tested compatibility matrix.

## !TR-NFR-002! Source integrity

Ordinary builds shall be read-only; only explicitly activated authoring operations may edit saved documentation.

## !TR-NFR-003! Syntax isolation

The extension shall respect protected syntax and escaping, without interfering with standard MyST and supported extensions.

## !TR-NFR-004! Incremental equivalence

Incremental builds shall be semantically equivalent to clean builds, including affected rendered references and views.

## !TR-NFR-005! Parallel equivalence

Parallel builds shall produce results equivalent to serial builds.

## !TR-NFR-006! Reproducibility

Equivalent input/configuration shall yield deterministic results, independent of processing order.

## !TR-NFR-007! Scalability

The extension shall support projects with thousands of objects and references; benchmark overhead and memory on reproducible datasets.

## !TR-NFR-008! Maintainability

The extension shall separate parser, scope, registry, allocation, relationship, presentation, validation and export concerns; isolate internal dependencies.
