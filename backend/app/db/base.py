from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):

    repr_cols_num = 3

    repr_cols = tuple()

    def __repr__(self):

        cols = []

        for column in self.__table__.columns[:self.repr_cols_num]:

            value = getattr(self, column.name)

            cols.append(
                f"{column.name}={value}"
            )

        return (
            f"<{self.__class__.__name__} "
            f"{', '.join(cols)}>"
        )