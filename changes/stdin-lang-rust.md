- **--stdin-lang now accepts `rs`** — Rust was missing from the
  `--stdin-lang` choices, so piped Rust exited 2 even though `.rs`
  files scan normally; the README language list, the usage error
  and the shell completions list `rs` too, covered by a new
  `TestStdinScan` case.
