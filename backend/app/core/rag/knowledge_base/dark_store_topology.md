# Dark Store & Warehouse Node Topology

Orders routed to a decommissioned or inactive fulfillment node (dark store or warehouse) will be
rejected by the WMS with a `NODE_INACTIVE` NACK. The topology routing table defines a fallback
node for every decommissioned node; remediation must reroute the order's `fulfillment_node_id` to
the designated fallback so the order lands on an ACTIVE node.
