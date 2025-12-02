# Invitation Site Constructor

Modular templates for assembling invitation/registration microsites quickly. Hand these files to any agent/developer and they can compose sections + form blocks without redoing foundation work.

## File Map

| File | Purpose |
| --- | --- |
| `layout-template.html` | General event/invitation layout with hero, about, schedule, hosts, venue, gallery, FAQ, and placeholder RSVP section |
| `base-styles.css` | Shared design tokens, layout primitives, section styles, and form styling |
| `registration-shell.html` | Standalone page showing how to compose a form using the blocks |
| `blocks/*.html` | Reusable form snippets (text field, email, select, checkbox list, radio group, textarea, consent, submit row) |

## How to Use

1. Duplicate `layout-template.html` into your project folder (rename as needed) and keep it linked to `base-styles.css`.
2. Drop your chosen registration form into the `<div class="form-shell">` inside the `#rsvp` section.
3. Compose the form with blocks found under `blocks/`:
   - `text-field.html` – single-line input (rename labels/attributes per field)
   - `email-field.html`
   - `select-field.html`
   - `checkbox-list.html`
   - `radio-group.html`
   - `textarea-field.html`
   - `consent-field.html`
   - `submit-row.html`
4. Wrap multiple blocks with layout helpers from `base-styles.css`:
   - `.inline-fields` (auto two-column)
   - `.form-shell` container
5. Customize colors/typography by editing CSS variables in `base-styles.css`.

### Example Assembly

```html
<div class="inline-fields">
  <!-- include blocks/text-field.html -->
  <!-- include blocks/text-field.html (rename label to Last name) -->
</div>
<!-- include blocks/email-field.html -->
<!-- include blocks/select-field.html -->
<!-- include blocks/textarea-field.html -->
<!-- include blocks/checkbox-list.html -->
<!-- include blocks/consent-field.html -->
<!-- include blocks/submit-row.html -->
```

Each block is pure HTML with class names already styled in the base CSS, so they can be copy-pasted or server-side included in any stack (static HTML, React, templating engines, etc.).

