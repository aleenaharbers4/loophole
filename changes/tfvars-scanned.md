- **`.tfvars` files are now scanned as Terraform** — `.tfvars` was
  missing from `LANG_BY_EXT`, so the variable files that routinely
  hold real credentials were skipped entirely (a hardcoded
  `db_password` in `prod.tfvars` reported nothing, while the same
  line in a `.tf` file fired SEC002). Clean variable files count as
  scanned with no findings; covered by a new selftest case next to
  the `.pyi` one.
