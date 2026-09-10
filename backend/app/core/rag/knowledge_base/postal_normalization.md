# Postal Code Normalization

Shipping addresses with a truncated or malformed postal code trigger an `INVALID_ZIP` NACK from
carrier validation. The postal directory maps each supported city to its canonical sanitized ZIP
code; remediation replaces `shipping_address.postal_code` with the directory's sanitized value for
the order's city.
