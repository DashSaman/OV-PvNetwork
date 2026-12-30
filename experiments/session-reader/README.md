# Offline OpenVPN status comparison

This experiment compares the native Python status reader with a long-running Go subprocess. It includes JSON encoding, pipe transfer and result decoding. Only generated status documents are used in CI. The worker reads standard input, has no controller or database access and is outside the native source bundle. No production service starts it.

From this directory on a disposable Linux host with Go and Python installed, run

```sh
go vet ./...
go test -race -count=1 ./...
tmp=$(mktemp -d)
CGO_ENABLED=0 go build -trimpath -o "$tmp/reader" .
python3 compare.py "$tmp/reader"
```

The comparison checks all fields, including IPv6 endpoints, counters and client IDs, for both CSV and tab-delimited synthetic status files. It also checks incomplete input, the pending handshake placeholder and a quoted common name. These examples do not establish parity for every malformed CSV dialect or numeric representation. There is no deployment recommendation based on parsing time alone.
