# RUDAR
In short, this is an ETL (Extract Transform Load) management tool. More specifically, this repo contains the ETL process, the management UI, the RAG system for transforming the extracted data, and the BI software for analyzing the organized data. 

Effectively, as a whole this system constructs a matrix of documents vs. questions. Where for each document and questions pair the system finds the answer. This is _a many needles in many haystacks_ problem. 

The project objective is to extract information from NI43-101 technical mining-engineering reports. These reports can be hundreds of pages long, and this system is fully capable of parsing and extracting the answers provided they exist in the text. 

This monolith repository contains everything required to bring the system to life. Using _Docker Compose_ the various components can be launched independently. Once all components are running you can expect to manage the ETL process via a fully loaded web application and analyze the results using _Apache Superset_, all while a distributed network of worker nodes processes further ETL processes.

## Usage
To learn how to use this system refer to [usage documentation](./docs/usage/usage.md).

## Technical
To learn about the technical side of this application refer to the [technical documentation](./docs/technical/technical.md).
