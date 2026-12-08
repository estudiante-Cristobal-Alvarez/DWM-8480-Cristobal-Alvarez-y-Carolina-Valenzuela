from graphql import GraphQLError
from graphql.language.ast import (
    FieldNode,
    FragmentSpreadNode,
    InlineFragmentNode,
    OperationDefinitionNode,
)
from graphql.validation import ValidationRule


class MaxFieldsRule(ValidationRule):
    MAX_FIELDS = 50

    def enter_operation_definition(
        self, node: OperationDefinitionNode, *_args
    ) -> None:

        count = 0
        pending = [(node.selection_set, frozenset())]

        # Limitar tambien el trabajo del propio evaluador.
        steps = 0
        max_steps = 10000

        while pending:

            selection_set, ancestors = pending.pop()

            if selection_set is None:
                continue

            for selection in selection_set.selections:

                steps += 1

                if steps > max_steps:
                    self.report_error(
                        GraphQLError(
                            "La consulta supera el limite de complejidad",
                            [node]
                        )
                    )
                    return

                if isinstance(selection, FieldNode):

                    count += 1

                    if count > self.MAX_FIELDS:
                        self.report_error(
                            GraphQLError(
                                f"La consulta supera el limite de "
                                f"{self.MAX_FIELDS} campos",
                                [node]
                            )
                        )
                        return

                    if selection.selection_set is not None:
                        pending.append(
                            (selection.selection_set, ancestors)
                        )

                elif isinstance(selection, InlineFragmentNode):

                    pending.append(
                        (selection.selection_set, ancestors)
                    )

                elif isinstance(selection, FragmentSpreadNode):

                    name = selection.name.value

                    if name in ancestors:
                        self.report_error(
                            GraphQLError(
                                "Fragmento GraphQL ciclico",
                                [selection]
                            )
                        )
                        return

                    fragment = self.context.get_fragment(name)

                    if fragment is not None:
                        pending.append((
                            fragment.selection_set,
                            ancestors | {name}
                        ))
