from sqlalchemy import ColumnExpressionArgument, Delete, Insert, Select, Update

QueryType = Select | Update | Delete | Insert
ColumnExpressionType = tuple[ColumnExpressionArgument[bool], ...]
