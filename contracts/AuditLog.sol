// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title AuditLog
 * @author UMBA YANGA IVON EXAUCE — UMBA Consulting Engineers
 * @notice Immutable on-chain audit trail for IoT security events.
 *         Every anomaly detected by the AI engine is logged here permanently.
 */
contract AuditLog {
    address public owner;
    uint256 public totalEvents;

    enum Severity { LOW, MEDIUM, HIGH, CRITICAL }

    struct SecurityEvent {
        uint256 eventId;
        string deviceId;
        Severity severity;
        string eventType;
        bytes32 payloadHash;
        uint256 anomalyScore;   // Stored as integer * 10000 for precision
        address reportedBy;
        uint256 timestamp;
    }

    mapping(uint256 => SecurityEvent) public events;
    mapping(string => uint256[]) public deviceEventIndex;

    event SecurityEventLogged(
        uint256 indexed eventId,
        string indexed deviceId,
        Severity severity,
        string eventType,
        uint256 timestamp
    );

    event CriticalAlert(
        uint256 indexed eventId,
        string indexed deviceId,
        uint256 timestamp
    );

    modifier onlyOwner() {
        require(msg.sender == owner, "AuditLog: not owner");
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Log a security event from the AI anomaly detection engine.
     * @param deviceId        Device that triggered the alert
     * @param severity        0=LOW, 1=MEDIUM, 2=HIGH, 3=CRITICAL
     * @param eventType       Human-readable event category
     * @param payloadHash     keccak256 hash of the raw MQTT payload
     * @param anomalyScore    Isolation Forest score * 10000 (e.g. -3500 = -0.35)
     */
    function logEvent(
        string memory deviceId,
        uint8 severity,
        string memory eventType,
        bytes32 payloadHash,
        int256 anomalyScore
    ) external returns (uint256) {
        require(severity <= 3, "AuditLog: invalid severity");

        totalEvents += 1;
        uint256 eventId = totalEvents;

        events[eventId] = SecurityEvent({
            eventId: eventId,
            deviceId: deviceId,
            severity: Severity(severity),
            eventType: eventType,
            payloadHash: payloadHash,
            anomalyScore: uint256(anomalyScore < 0 ? -anomalyScore : anomalyScore),
            reportedBy: msg.sender,
            timestamp: block.timestamp
        });

        deviceEventIndex[deviceId].push(eventId);

        emit SecurityEventLogged(eventId, deviceId, Severity(severity), eventType, block.timestamp);

        if (Severity(severity) == Severity.CRITICAL) {
            emit CriticalAlert(eventId, deviceId, block.timestamp);
        }

        return eventId;
    }

    function getEvent(uint256 eventId) external view returns (SecurityEvent memory) {
        require(eventId > 0 && eventId <= totalEvents, "AuditLog: event not found");
        return events[eventId];
    }

    function getDeviceEvents(string memory deviceId) external view returns (uint256[] memory) {
        return deviceEventIndex[deviceId];
    }

    function getDeviceEventCount(string memory deviceId) external view returns (uint256) {
        return deviceEventIndex[deviceId].length;
    }
}
