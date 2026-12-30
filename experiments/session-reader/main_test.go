package main

import (
	"strings"
	"testing"
)

func TestReadOnlyProtocol(t *testing.T) {
	var out strings.Builder
	input := "\"END\\n\"\n\"CLIENT_LIST,broken\\nEND\\n\"\ninvalid\n\"incomplete\"\n"
	if err := serve(strings.NewReader(input), &out); err != nil || out.String() != "[]\nnull\nnull\nnull\n" {
		t.Fatalf("unexpected stream result %q %v", out.String(), err)
	}
}

func TestHeaderMappingAndBounds(t *testing.T) {
	row := "HEADER,CLIENT_LIST,Real Address,Common Name,Bytes Sent,Bytes Received,Connected Since (time_t),Client ID\n" +
		"CLIENT_LIST,[::1]:8080,UNDEF,10,20,1,6\nCLIENT_LIST,[::1]:8080,UNDEF-Lab,90,110,1,7\nEND\n"
	for _, text := range []string{row, strings.ReplaceAll(row, ",", "\t")} {
		got := parse(text)
		if len(got) != 1 || got[0].Name != "UNDEF-Lab" || got[0].Rx != 110 || got[0].Tx != 90 || got[0].ID == nil || *got[0].ID != 7 {
			t.Fatalf("invalid result %+v", got)
		}
	}
	for _, bad := range []string{strings.Replace(row, "110", "-3", 1), strings.Replace(row, "110", "9223372036854775808", 1),
		strings.Replace(row, "UNDEF-Lab", "bad name", 1), strings.Repeat("X", maxDocument) + "\nEND"} {
		if parse(bad) != nil {
			t.Fatal("invalid input accepted")
		}
	}
}
