# Data description

The project uses historical Madrid traffic observations from the MTD. Two processed CSV files are included: `clean_transport_data.csv` and `final_transport_data.csv`. Complete and subset download directories are also present in the original workspace.

Raw MTD redistribution should be avoided unless the provider licence explicitly permits it. The repository should publish only derived, de-identified, and licence-compliant outputs.

Key mappings include `node_mapping.csv`, `sensor_to_node.pkl`, and `node_to_sensor.pkl`. These artifacts transfer sensor identifiers to road-network nodes.
