"""Vault checker regressions; fixtures create Git trees, never commits."""
import importlib.util
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location('check_vault', ROOT / 'scripts/check_vault.py')
checker = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(checker)


class VaultCheckerTest(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory()
        self.addCleanup(self.scratch.cleanup)
        self.root = Path(self.scratch.name)
        self.git('init', '-q')
        (self.root / 'vault').mkdir()
        (self.root / 'scripts').mkdir()
        (self.root / '.githooks').mkdir()
        shutil.copy2(ROOT / 'scripts/check_vault.py', self.root / 'scripts/check_vault.py')
        shutil.copy2(ROOT / '.githooks/pre-commit', self.root / '.githooks/pre-commit')
        self.source = self.root / 'source with spaces.py'
        self.source.write_text('def generate():\n    return 1\n')
        (self.root / 'README.md').write_text('# Fixture\n')
        (self.root / '.gitignore').write_text('ignored.txt\n')
        self.index = self.root / 'vault/Index.md'
        self.note = self.root / 'vault/Worker.md'
        self.index.write_text(self.topic('Index', 'README.md: Fixture', '[[Worker|worker]] [[Worker#Gotchas]]'))
        self.note.write_text(self.topic('Worker', 'source with spaces.py: generate', '## Gotchas\n'))
        self.baseline()

    def git(self, *args):
        return subprocess.check_output(['git', *args], cwd=self.root, text=True).strip()

    def topic(self, title, source, body=''):
        return f'''---
type: concept
summary: "Fixture"
source:
  - "{source}"
status: verified
reviewed: 2026-12-08
revision: 0000000000000000000000000000000000000000
---
# {title}
{body}
'''

    def baseline(self):
        self.git('add', '-A')
        # git diff accepts a tree as HEAD. This gives a tracked baseline without
        # creating a commit or branch, sufficient for working-tree/hook cases.
        (self.root / '.git/HEAD').write_text(self.git('write-tree') + '\n')

    def modify_source(self):
        self.source.write_text('def generate():\n    return 2\n')

    def couple(self, **kwargs):
        return checker.check_changes(self.root, **kwargs)

    def hook(self):
        return subprocess.run(['sh', '.githooks/pre-commit'], cwd=self.root,
                              capture_output=True, text=True)

    def test_clean_structure_and_coupling(self):
        self.assertEqual(checker.check(self.root), ([], []))
        self.assertEqual(self.couple(strict=True), ([], []))

    def test_unstaged_source_warns_or_errors(self):
        self.modify_source()
        errors, warnings = self.couple()
        self.assertEqual(errors, [])
        self.assertIn('vault/Worker.md', warnings[0])
        errors, warnings = self.couple(strict=True)
        self.assertIn('source with spaces.py', errors[0])
        self.assertEqual(warnings, [])

    def test_editing_note_clears_coupling(self):
        self.modify_source()
        self.assertTrue(self.couple(strict=True)[0])
        self.note.write_text(self.note.read_text() + '\nReviewed revised behavior.\n')
        self.assertEqual(self.couple(strict=True), ([], []))

    def test_staged_source_is_detected_even_after_unstaged_reversal(self):
        self.modify_source()
        self.git('add', self.source.name)
        self.source.write_text('def generate():\n    return 1\n')
        self.assertTrue(self.couple(strict=True)[0])

    def test_staged_note_counts_as_changed(self):
        self.modify_source()
        self.note.write_text(self.note.read_text() + '\nReviewed.\n')
        self.git('add', 'vault/Worker.md')
        self.assertEqual(self.couple(strict=True), ([], []))

    def test_untracked_source_and_note(self):
        self.source = self.root / 'new.py'
        self.source.write_text('def generate(): pass\n')
        self.note.write_text(self.topic('Worker', 'new.py: generate'))
        self.baseline()
        self.git('rm', '--cached', 'new.py')
        self.assertTrue(self.couple(strict=True)[0])
        self.note.write_text(self.note.read_text() + '\nReviewed.\n')
        self.assertEqual(self.couple(strict=True), ([], []))

    def test_ignored_and_uncited_changes_do_not_trigger_reviews(self):
        (self.root / 'ignored.txt').write_text('private')
        (self.root / 'unrelated.txt').write_text('unrelated')
        self.assertNotIn('ignored.txt', checker.changed_paths(self.root))
        self.assertEqual(self.couple(strict=True), ([], []))

    def test_multiple_citing_notes_must_all_be_reviewed(self):
        self.index.write_text(self.topic('Index', 'source with spaces.py: generate', '[[Worker]]'))
        self.baseline()
        self.modify_source()
        self.note.write_text(self.note.read_text() + '\nReviewed.\n')
        errors, _ = self.couple(strict=True)
        self.assertIn('vault/Index.md', errors[0])
        self.assertNotIn('vault/Worker.md', errors[0])

    def test_trailer_allows_unchanged_notes(self):
        self.modify_source()
        trailers = self.root / 'message.txt'
        trailers.write_text('PR text\n\nVault-Reviewed: Worker, Index\n')
        self.assertEqual(self.couple(strict=True, trailers_from=trailers), ([], []))

    def test_trailer_unknown_or_ambiguous_note_is_error(self):
        reviewed, errors = checker.reviewed_notes(self.root, 'Vault-Reviewed: Missing')
        self.assertFalse(reviewed)
        self.assertIn('unknown or ambiguous', errors[0])
        (self.root / 'vault/nested').mkdir()
        (self.root / 'vault/nested/Worker.md').write_text(self.note.read_text())
        self.assertTrue(checker.reviewed_notes(self.root, 'Vault-Reviewed: Worker')[1])
        self.assertEqual(checker.reviewed_notes(self.root, 'Vault-Reviewed: nested/Worker.md'),
                         ({'vault/nested/Worker.md'}, []))

    def test_missing_trailer_file_fails(self):
        self.assertTrue(self.couple(trailers_from=self.root / 'absent.txt')[0])

    def test_empty_trailer_does_not_consume_next_line(self):
        reviewed, errors = checker.reviewed_notes(self.root, 'Vault-Reviewed:\nWorker\n')
        self.assertFalse(reviewed)
        self.assertTrue(errors)

    def test_base_uses_triple_dot_and_excludes_working_tree(self):
        with patch.object(checker, 'git_paths', return_value={'source with spaces.py'}) as run:
            self.assertTrue(self.couple(base='origin/main', strict=True)[0])
        run.assert_called_once_with(self.root, 'diff', '--name-only', '-z', '--no-renames',
                                    'origin/main...HEAD', '--')

    def test_invalid_base_fails_closed(self):
        self.assertTrue(self.couple(base='does-not-exist', strict=True)[0])

    def test_normal_checks_still_run_with_changed_mode(self):
        self.note.write_text(self.note.read_text() + '\n[[Missing]]\n')
        result = subprocess.run(['python3', 'scripts/check_vault.py', '--changed', '--strict'],
                                cwd=self.root, capture_output=True, text=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn('unresolved', result.stdout)

    def test_hook_blocks_staged_cited_source_then_accepts_note_review(self):
        self.modify_source()
        self.git('add', self.source.name)
        blocked = self.hook()
        self.assertEqual(blocked.returncode, 1, blocked.stdout + blocked.stderr)
        self.assertIn('review citing notes: vault/Worker.md', blocked.stdout)
        self.note.write_text(self.note.read_text() + '\nReviewed.\n')
        self.git('add', 'vault/Worker.md')
        allowed = self.hook()
        self.assertEqual(allowed.returncode, 0, allowed.stdout + allowed.stderr)
        self.assertIn('0 error(s), 0 warning(s)', allowed.stdout)

    def test_hook_fast_path_and_staged_vault_validation(self):
        self.note.write_text(self.note.read_text() + '\n[[Missing]]\n')
        (self.root / 'unrelated.txt').write_text('new')
        self.git('add', 'unrelated.txt')
        self.assertEqual(self.hook().returncode, 0)
        self.git('add', 'vault/Worker.md')
        self.assertEqual(self.hook().returncode, 1)

    def test_deleted_source_is_not_silently_ignored(self):
        self.source.unlink()
        self.assertTrue(self.couple(strict=True)[0])
        self.assertTrue(any('missing source file' in error for error in checker.check(self.root)[0]))

    def test_vault_sources_do_not_create_change_coupling(self):
        self.note.write_text(self.topic('Worker', 'vault/Index.md: Index'))
        self.baseline()
        self.index.write_text(self.index.read_text() + '\nReviewed.\n')
        self.assertEqual(self.couple(strict=True), ([], []))


if __name__ == '__main__':
    unittest.main()
