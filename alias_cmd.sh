# EXPORT ALIASES AND VARIABLES
# Docker ps list Column level filter
# docker ps -f "status=running" --format "{{.ID}}\t{{.Names}}"
# You can use any of these in --format:
# Placeholder	Description
# {{.ID}}	Container ID
# {{.Names}}	Container name
# {{.Image}}	Image name
# {{.Status}}	Container status
# {{.Ports}}	Published ports
# {{.Command}}	Command
# {{.CreatedAt}}	Creation time
# {{.RunningFor}}	How long it’s been running

# Variables
_dkdomain='ssh -t NaveenKit@naveen.docker'
_pyspark='docker exec -it spark-master /spark/bin/pyspark'
_hive='docker exec -it hive-server hive'
_spark_master_bash='docker exec -it spark-master /bin/bash'
_spark_master='docker exec -it spark-master $1'
_hive_server_bash='docker exec -it hive-server /bin/bash'
_namenode_bash='docker exec -it namenode /bin/bash'
_hdfs='docker exec -it namenode hdfs dfs $1'
_docker='docker $1'

# Aliases
# SSH Aliases
alias labs='ssh labs@academybeta.selfmade.ninja'
alias root='ssh root@selfmade.ninja'
alias nkdklabs='ssh NaveenKit@naveen.docker'

# Docker Aliases
alias pyspark="${_dkdomain} ${_pyspark}"
alias spark_master_bash="${_dkdomain} ${_spark_master_bash}"
alias spark="${_dkdomain} ${_spark_master}"
alias namenode_bash="${_dkdomain} ${_namenode_bash}"
alias hdfs="${_dkdomain} ${_hdfs}"
alias hive="${_dkdomain} ${_hive}"
alias hive_server_bash="${_dkdomain} ${_hive_server_bash}"
alias dockernk="${_dkdomain} ${_docker}"
