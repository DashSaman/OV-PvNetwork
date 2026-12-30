// Command session-reader is an offline shadow of the native OpenVPN reader.
// It has no controller credentials, network client, database or management socket.
// Stdin is a bounded status document per line, encoded as a JSON string.
// Stdout is one JSON array per complete document, or null on invalid input.
package main

import (
	"bufio"
	"encoding/csv"
	"encoding/json"
	"io"
	"os"
	"strconv"
	"strings"
)

const maxDocument = 4 << 20

type sample struct {
	Name   string `json:"name"`
	Remote string `json:"remote"`
	Since  int64  `json:"since"`
	Rx     int64  `json:"rx"`
	Tx     int64  `json:"tx"`
	ID     *int64 `json:"client_id,omitempty"`
}

func matches(s string, max int, allowed string) bool {
	if len(s) == 0 || len(s) > max {
		return false
	}
	for i := 0; i < len(s); i++ {
		if !strings.ContainsRune(allowed, rune(s[i])) {
			return false
		}
	}
	return true
}

func parse(raw string) []sample {
	if len(raw) > maxDocument {
		return nil
	}
	text := strings.TrimSpace(raw)
	lines := strings.Split(text, "\n")
	if len(lines) == 0 || strings.TrimSpace(lines[len(lines)-1]) != "END" {
		return nil
	}
	positions := [6]int{1, 2, 8, 5, 6, 10}
	columns := [6]string{"Common Name", "Real Address", "Connected Since (time_t)", "Bytes Received", "Bytes Sent", "Client ID"}
	out := make([]sample, 0)
	for _, line := range lines {
		if !strings.HasPrefix(line, "CLIENT_LIST") && !strings.HasPrefix(line, "HEADER") {
			continue
		}
		reader := csv.NewReader(strings.NewReader(line))
		if strings.ContainsRune(line, '\t') {
			reader.Comma = '\t'
		}
		row, err := reader.Read()
		if err != nil || len(row) == 0 {
			return nil
		}
		if len(row) > 2 && row[0] == "HEADER" && row[1] == "CLIENT_LIST" {
			for j, label := range columns {
				positions[j] = -1
				for k, field := range row[2:] {
					if field == label {
						positions[j] = k + 1
					}
				}
			}
			continue
		}
		if row[0] != "CLIENT_LIST" {
			continue
		}
		for _, n := range positions[:5] {
			if n < 1 || n >= len(row) {
				return nil
			}
		}
		entry := sample{Name: row[positions[0]], Remote: row[positions[1]]}
		for i, v := range []*int64{&entry.Since, &entry.Rx, &entry.Tx} {
			n, err := strconv.ParseInt(strings.TrimSpace(row[positions[i+2]]), 10, 64)
			if err != nil || n < 0 {
				return nil
			}
			*v = n
		}
		if entry.Name == "UNDEF" {
			continue
		}
		if !matches(entry.Name, 64, "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789_-") ||
			!matches(entry.Remote, 128, "0123456789ABCDEFabcdef:.[]") {
			return nil
		}
		if id := positions[5]; id > 0 && id < len(row) && matches(row[id], 19, "0123456789") {
			v, err := strconv.ParseInt(row[id], 10, 64)
			if err != nil {
				return nil
			}
			entry.ID = &v
		}
		out = append(out, entry)
	}
	return out
}

func serve(in io.Reader, out io.Writer) error {
	scanner := bufio.NewScanner(in)
	scanner.Buffer(make([]byte, 64*1024), maxDocument*6+2)
	encoder := json.NewEncoder(out)
	for scanner.Scan() {
		var raw string
		var rows []sample
		if json.Unmarshal(scanner.Bytes(), &raw) == nil {
			rows = parse(raw)
		}
		if err := encoder.Encode(rows); err != nil {
			return err
		}
	}
	return scanner.Err()
}

func main() {
	if serve(os.Stdin, os.Stdout) != nil {
		os.Exit(1)
	}
}
