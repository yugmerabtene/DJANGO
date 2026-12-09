#!/bin/sh

base="${MYSQL_DATABASE:-gestion_membres}"
utilisateur="${MYSQL_USER:-gestion}"

mysql --protocol=socket -uroot -p"${MYSQL_ROOT_PASSWORD}" <<SQL
GRANT ALL PRIVILEGES ON \`test_${base}\`.* TO '${utilisateur}'@'%';
FLUSH PRIVILEGES;
SQL
