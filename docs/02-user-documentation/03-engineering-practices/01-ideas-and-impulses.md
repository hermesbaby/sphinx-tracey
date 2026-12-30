# Ideas and impulses

**DR;TL:** This chapter collects ways to use Tracey in an engineering organization that go beyond its syntax. The first idea combines pull requests with approval items: pull requests record approvals within the engineering team, and approval items record approvals by stakeholders outside it.

Informative chapter of the user documentation. It describes suggestions, not requirements, planned features or statements of regulatory conformity. The examples use current functionality unless a passage says otherwise. See the [user guide](../01-user-guide/index.md) for authoring and the [user reference](../04-reference/index.md) for the exact configuration.

## Who approved this requirement?

A specification needs an answer to this question, but not every approver works in the same way. Engineers use branches and pull requests every day. A customer, a clinical expert or a head of department usually has no account on the Git server and does not review Markdown.

Two complementary mechanisms cover both groups.

| Approver                             | Mechanism                        | Where the approval is recorded             |
| ------------------------------------ | -------------------------------- | ------------------------------------------ |
| Member of the engineering workflow   | Reviewed and merged pull request | Git server                                 |
| Stakeholder outside the Git workflow | Approval item in the document    | Document, with a reference to the evidence |

~~~{figure} ../../_figures/auditor-approval_paths.drawio.svg
:alt: Engineers approve directly in the pull request. The evidence of a stakeholder without a Git account becomes an approval item, which enters the main branch through a pull request. A missing approval stops the build, a later change of the requirement does not.

Two paths for an approval. Both meet in the pull request.
~~~

### Engineering approval: the pull request

The rule is simple: everything on the main branch was reviewed and approved in a pull request. No additional items are necessary. Repeating the engineering approval in the text creates a second record that can contradict the first one.

The rule is only as reliable as its enforcement. Consider the following settings of the Git server:

- Protect the main branch and require at least one approval, without exceptions for administrators.
- Discard existing approvals when new commits arrive.
- Assign responsible reviewers to the relevant directories.

A written procedure explains what an approval means, for example "technically correct and complete", and who may give it. The Git server does not record this meaning by itself.

A merge is not a signature. A documented procedure defines which review and approval semantics a protected pull request supports, who is authorized, and when the reviewed revision becomes effective. Alternatively, the pipeline produces the released document and a suitable external quality management system records its approval. The responsible organization decides which approach is sufficient for its intended use. Tracey cannot independently verify an approver's authority or the meaning of a merge.

~~~{figure} ../../_figures/auditor-approval_gap.drawio.svg
:alt: A pull request records identity, time and a commit, but by itself may not establish approval meaning, authority or effective date.

Git review records and organizational approval evidence are complementary.
~~~

### Stakeholder approval: an approval item

An approval is an event. It has a date, a subject, an approver and evidence. A direct link from a requirement to a stakeholder has no place for this information. A separate approval item does.

The example uses three families: `STK` for stakeholders, `STR` for stakeholder requirements and `APR` for approvals. Tracey has no built-in approval relationship, so `conf.py` defines the vocabulary:

~~~python
extensions = ["sphinx_tracey"]
project = "Approval example"
tracey_vocabulary = {
    "inline": """
relationships:
  approves:
    forward: approves
    inverse: [is approved by, approved by]
    families: {source: APR, target: STR}
  given-by:
    forward: given by
    families: {source: APR, target: STK}
""",
}
tracey_constraints = [
    {"family": "STR", "type": "approves", "min": 1},
]
~~~

The document then contains the approval as ordinary text:

~~~markdown
# Alarm concept

## Head of nursing ^STK-001

Speaks for the nursing staff.

## Audible alarm ^STR-001

The alarm shall be audible in the corridor.

## Response time ^REQ-001

The pump shall raise the alarm within 10 seconds.

## Approval of the alarm concept ^APR-001

Approves STR-001.

Given by STK-001.

Approved at commit 1a2b3c4 on 2026-12-30. Evidence: signed minutes.
~~~

The constraint applies to `STR` only. Internal requirements such as `REQ-001` need no stakeholder approval, because the pull request covers them. A strict build (`-W`) reacts as follows:

| Situation                                        | Result                                                   |
| ------------------------------------------------ | -------------------------------------------------------- |
| The approval exists.                             | The build passes.                                        |
| The approval is missing.                         | The build fails and names the unapproved requirement.    |
| A requirement links directly to a stakeholder.   | The build fails, because the families do not match.      |
| The requirement text changes after the approval. | The build passes. **Tracey does not notice the change.** |

Use roles rather than personal names for stakeholders, especially in public repositories. The evidence can contain the name.

### How both mechanisms work together

The approval item enters the main branch through a pull request like any other text. A reviewer therefore confirms that the evidence exists and matches the recorded commit. The pull request approval covers the record, and the record covers the stakeholder.

### Limits

- **The item is a claim, not a signature.** An author writes it on behalf of the stakeholder. Tracey checks that the statement exists, not that it is true. Where a regulation requires a signature, obtain it in a suitable system and refer to it as evidence.
- **The link refers to an identifier, not to a version.** The recorded commit shows which text the stakeholder approved. Comparing it with the current text is a manual review task today.

### Impulse for the future: outdated approvals

Tracey could report an approval that is older than the last change of the approved item. This requires a comparison of item contents between two revisions, which is close to the *semantic diff between revisions* in the [evolution strategy](../../06-evolution/01-evolution-strategy.md#candidate-capabilities). Open questions include:

- Which changes invalidate an approval? A corrected typing error probably does not, but a changed limit does.
- Does a change of a subordinate item affect the approval of the item that contains it?
- How does the author record the approved revision so that Tracey can read it reliably?

This is an idea without a commitment. It follows the [adoption process](../../06-evolution/01-evolution-strategy.md#adoption-process) before it becomes a requirement.

## Contribute an idea

New ideas are welcome in this chapter. Describe the practical problem first, then the approach, and state its limits. Mark clearly what works today and what does not exist yet.
