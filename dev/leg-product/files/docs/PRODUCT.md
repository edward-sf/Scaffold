# Wordcount: Product Specification

## What it is

A Python library that counts the words in a text. It has no user interface and no dependencies.

## Guarantees

1. Text given to the library is only read and counted, never evaluated or run.
2. A file that cannot be read is reported as an error. The library never counts text it could not read.

## Out of scope

Counting characters and lines, and any command-line or web interface.
