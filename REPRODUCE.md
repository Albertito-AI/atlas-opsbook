# Opsbook · Reproducibility exercise

**A control passes on its standard example. Could it still miss the event it was designed to catch?**

Use the [2 January 2027 source snapshot](https://github.com/Albertito-AI/atlas-opsbook/tree/bd30d6079c134526a770fce68bece4b3af868f16). Write down your decision and the passage or value on which it depends before opening the guide.

<details>
<summary>Review the reasoning</summary>

Run one true example and one near miss. Record the trigger, expected decision and observed decision separately.

**Boundary of the conclusion**
A successful execution can still be a wrong decision.

</details>

## Find the evidence

- [README.md](https://github.com/Albertito-AI/atlas-opsbook/blob/bd30d6079c134526a770fce68bece4b3af868f16/README.md)
- [docs/ARTIFACT_INTEGRITY.md](https://github.com/Albertito-AI/atlas-opsbook/blob/bd30d6079c134526a770fce68bece4b3af868f16/docs/ARTIFACT_INTEGRITY.md)
- [docs/EXECUTION_QUEUE.md](https://github.com/Albertito-AI/atlas-opsbook/blob/bd30d6079c134526a770fce68bece4b3af868f16/docs/EXECUTION_QUEUE.md)
- [docs/OPERATING.md](https://github.com/Albertito-AI/atlas-opsbook/blob/bd30d6079c134526a770fce68bece4b3af868f16/docs/OPERATING.md)

## Compare the workflow

Replay one packaging fault and three counterexamples across two project types. Identify where an instruction applies.

Use [pytest parametrisation](https://docs.pytest.org/en/stable/how-to/parametrize.html) as the reference point. Keep inputs and scoring criteria fixed. Record errors before comparing elapsed times.

- **Measure** Regressions caught and clean scenarios incorrectly blocked.
- **Scope** Use a shared list of scenarios and inspect executable modes after unpacking.

This is a comparison design. It makes no claim of superiority.

## Check a local copy

The following command checks the selected bytes at the linked revision from the repository root using GNU coreutils. It reads local files only. If a file differs, check the revision and line endings before relying on it. A later revision may legitimately differ.

```sh
sha256sum --check <<'DIGESTS'
f1ed7cbf3476aad3bbf7af983045d3a5a29946e2d6f34df7e9ff390a6b19ec36  README.md
1b9a9c3da5266c212fa2ecf23936c48d77fcf7bb8a44ee56a24e52b386a729ab  docs/ARTIFACT_INTEGRITY.md
5f5dbb5df9a810608ba7e2652a9237724f9baf0012915dae50e896d4c69c3bb6  docs/EXECUTION_QUEUE.md
5002efb3123ad8d4da22626d152b4ba19e07671fc941fecaef71e8297c2a432e  docs/OPERATING.md
DIGESTS
```

These digests check the selected files. They cannot establish the correctness of a decision. Keep your source revision, evidence, decision and any unresolved issue together.
