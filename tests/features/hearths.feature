Feature: The eight hearth states
  Three hearths, each open or closed, give eight patterns. All eight are used once.

  Scenario: Every pattern has exactly one meaning
    Then there are 8 distinct hearth patterns
    And every combination of three hearths is used

  Scenario Outline: Reading the pattern of each state
    Then the state <state> shows <pattern>

    Examples:
      | state | pattern |
      | QUIET | 000     |
      | S0    | 100     |
      | S1    | 010     |
      | S2    | 001     |
      | S3    | 110     |
      | S4    | 011     |
      | ACK   | 101     |
      | NACK  | 111     |

  Scenario Outline: Misreading one hearth
    Then misreading one hearth of <state> gives <others>

    Examples:
      | state | others       |
      | ACK   | S0 S2 NACK   |
      | NACK  | S3 S4 ACK    |
      | QUIET | S0 S1 S2     |
      | S0    | QUIET S3 ACK |
