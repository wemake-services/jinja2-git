import subprocess  # noqa: S404

from jinja2 import nodes
from jinja2.ext import Extension
from jinja2.parser import Parser
from typing_extensions import override


class GitExtension(Extension):
    """Render the current Git commit hash or nearest reachable tag."""

    tags = {'gitcommit', 'gittag'}  # noqa: RUF012

    @override
    def parse(self, parser: Parser) -> nodes.Output:
        """Main method to render data into the template."""
        token = next(parser.stream)
        lineno = token.lineno
        if token.value == 'gittag':
            tag = self.call_method('_git_tag', lineno=lineno)
            return nodes.Output([tag], lineno=lineno)

        if parser.stream.skip_if('name:short'):
            parser.stream.skip(1)
            short = parser.parse_expression()
        else:
            short = nodes.Const(False)  # noqa: WPS425, FBT003

        commit = self.call_method('_commit_hash', [short], [], lineno=lineno)
        return nodes.Output([commit], lineno=lineno)

    def _commit_hash(self, short: bool) -> str:  # noqa: FBT001
        command = [
            'git',
            'rev-parse',
            '--short' if short else '--verify',
            'HEAD',
        ]

        return self._run_git(command)

    def _git_tag(self) -> str:
        return self._run_git(['git', 'describe', '--tags', '--abbrev=0'])

    def _run_git(self, command: list[str]) -> str:
        output = subprocess.check_output(command)  # noqa: S603
        return output.decode('utf-8').strip()
