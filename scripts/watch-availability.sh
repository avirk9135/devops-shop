#!/bin/bash
# Requests the shop five times a second and reports failures.
# Run it while killing a pod or rolling out a new version.
# Usage: ./watch-availability.sh [seconds]
end=$((SECONDS + ${1:-60}))
ok=0 failed=0 last=
while ((SECONDS < end)); do
    if page=$(curl -fs --max-time 3 http://localhost:30080/); then
        ok=$((ok + 1))
        version=$(grep -oP 'id="version">\K[^<]+' <<< "$page")
        [[ $version != "$last" ]] && echo "$(date +%T) served by version $version"
        last=$version
    else
        failed=$((failed + 1))
        echo "$(date +%T) request failed"
    fi
    sleep 0.2
done
echo "Successful requests: $ok, failed requests: $failed"
