# Database Commands Reference

## PostgreSQL
```bash
pg_isready -h <host> -p 5432
psql -c "SELECT count(*) FROM pg_stat_activity;"
psql -c "SELECT pid, now()-query_start AS dur, query FROM pg_stat_activity WHERE state='active';"
```

## MySQL
```bash
mysqladmin -h <host> -u <user> -p ping
mysql -e "SHOW PROCESSLIST;"
```

## Redis
```bash
redis-cli -h <host> ping
redis-cli info memory
```

## MongoDB
```bash
mongosh --eval "db.adminCommand('ping')"
```
