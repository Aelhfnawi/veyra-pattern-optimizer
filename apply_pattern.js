/**
 * Fill the Veyra party Attack Pattern form (#pattern-party) with the recommended pattern.
 * Run in the browser console on the page that shows the form. It does NOT save:
 * check the form, then click "Save & activate strategy" yourself.
 */
(() => {
  'use strict';
  const form = document.querySelector('#pattern-party');
  if (!form) throw new Error('Party form not found. Open the party Attack Pattern panel first.');

  /** Set a field, confirm the value was accepted, and notify the page. */
  const set = (field, value, label) => {
    if (!field) throw new Error(`Missing field: ${label}`);
    field.value = value;
    if (field.value !== value) throw new Error(`Option not available for ${label}: ${value}`);
    field.dispatchEvent(new Event('input', { bubbles: true }));
    field.dispatchEvent(new Event('change', { bubbles: true }));
  };

  // Meteor, Slash, Dominion, then empty slots (each skill is allowed only once)
  const ROTATION = ['adv:9', '0', 'adv:11', '', '', ''];

  set(form.querySelector('[name="pattern_target_rule"]'), 'lowest_hp', 'target');

  form.querySelectorAll('.priority-list .priority-remove').forEach((button) => button.click());
  form.querySelector('.priority-add').click();
  const rows = form.querySelectorAll('.priority-list .priority-row');
  if (rows.length !== 1) throw new Error(`Expected 1 priority rule, found ${rows.length}`);
  const rule = (name) => rows[0].querySelector(`[data-field="${name}"]`);
  set(rule('condition'), 'enemies_alive', 'condition');
  set(rule('value'), '2', 'threshold');
  set(rule('skill_id'), 'adv:12', 'priority skill');
  rule('skip_if_effect_active').checked = false;

  const slots = form.querySelectorAll('select[name="pattern_skill_id[]"]');
  if (slots.length !== ROTATION.length) throw new Error(`Expected 6 rotation slots, found ${slots.length}`);
  slots.forEach((slot, i) => set(slot, ROTATION[i], `rotation ${i + 1}`));
  form.querySelectorAll('[name^="pattern_skip_effect_active"]').forEach((box) => { box.checked = false; });

  console.table([...slots].map((s, i) => ({ slot: i + 1, skill: s.selectedOptions[0].text.trim() })));
  console.log('Filled. Check the form, then click Save & activate.');
})();
