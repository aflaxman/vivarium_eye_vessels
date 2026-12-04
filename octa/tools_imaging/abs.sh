#!/bin/bash
# Usage: abs.sh PMID[,PMID...]  -> plain-text abstracts from NCBI efetch
curl -sS -m 60 "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&id=$1&rettype=abstract&retmode=text" | grep -v "^Author information\|^Copyright\|^Conflict of interest\|^Erratum\|^Comment in\|^([0-9]*)" | cut -c1-3000
