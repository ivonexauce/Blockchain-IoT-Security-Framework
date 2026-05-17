// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

/**
 * @title DeviceRegistry
 * @author UMBA YANGA IVON EXAUCE — UMBA Consulting Engineers
 * @notice Zero-Trust IoT device identity and access control registry.
 *         Only registered, authorized devices may publish to the network.
 */
contract DeviceRegistry {
    address public owner;

    enum DeviceStatus { UNREGISTERED, ACTIVE, SUSPENDED, REVOKED }

    struct Device {
        string deviceId;
        string deviceType;
        address registeredBy;
        uint256 registeredAt;
        DeviceStatus status;
        uint256 alertCount;
        uint256 lastSeen;
    }

    mapping(bytes32 => Device) private devices;
    bytes32[] public deviceKeys;

    event DeviceRegistered(string indexed deviceId, string deviceType, address registeredBy, uint256 timestamp);
    event DeviceStatusChanged(string indexed deviceId, DeviceStatus oldStatus, DeviceStatus newStatus);
    event DeviceAlertIncrement(string indexed deviceId, uint256 newAlertCount);
    event DeviceHeartbeat(string indexed deviceId, uint256 timestamp);

    modifier onlyOwner() {
        require(msg.sender == owner, "DeviceRegistry: caller is not owner");
        _;
    }

    modifier deviceExists(string memory deviceId) {
        require(
            devices[keccak256(bytes(deviceId))].registeredAt != 0,
            "DeviceRegistry: device not registered"
        );
        _;
    }

    constructor() {
        owner = msg.sender;
    }

    /**
     * @notice Register a new IoT device on-chain.
     * @param deviceId Unique device identifier (e.g., TEMP_SENSOR-0001)
     * @param deviceType Device category (temperature_sensor, smart_meter, etc.)
     */
    function registerDevice(string memory deviceId, string memory deviceType) external onlyOwner {
        bytes32 key = keccak256(bytes(deviceId));
        require(devices[key].registeredAt == 0, "DeviceRegistry: already registered");

        devices[key] = Device({
            deviceId: deviceId,
            deviceType: deviceType,
            registeredBy: msg.sender,
            registeredAt: block.timestamp,
            status: DeviceStatus.ACTIVE,
            alertCount: 0,
            lastSeen: block.timestamp
        });

        deviceKeys.push(key);
        emit DeviceRegistered(deviceId, deviceType, msg.sender, block.timestamp);
    }

    /**
     * @notice Check if a device is authorized to publish.
     */
    function isAuthorized(string memory deviceId) external view returns (bool) {
        bytes32 key = keccak256(bytes(deviceId));
        return devices[key].status == DeviceStatus.ACTIVE;
    }

    /**
     * @notice Increment alert count and optionally suspend high-risk devices.
     */
    function recordAlert(string memory deviceId) external deviceExists(deviceId) {
        bytes32 key = keccak256(bytes(deviceId));
        devices[key].alertCount += 1;
        emit DeviceAlertIncrement(deviceId, devices[key].alertCount);

        // Auto-suspend after 10 high-severity alerts
        if (devices[key].alertCount >= 10 && devices[key].status == DeviceStatus.ACTIVE) {
            DeviceStatus old = devices[key].status;
            devices[key].status = DeviceStatus.SUSPENDED;
            emit DeviceStatusChanged(deviceId, old, DeviceStatus.SUSPENDED);
        }
    }

    function updateStatus(string memory deviceId, DeviceStatus newStatus) external onlyOwner deviceExists(deviceId) {
        bytes32 key = keccak256(bytes(deviceId));
        DeviceStatus old = devices[key].status;
        devices[key].status = newStatus;
        emit DeviceStatusChanged(deviceId, old, newStatus);
    }

    function heartbeat(string memory deviceId) external deviceExists(deviceId) {
        bytes32 key = keccak256(bytes(deviceId));
        devices[key].lastSeen = block.timestamp;
        emit DeviceHeartbeat(deviceId, block.timestamp);
    }

    function getDevice(string memory deviceId) external view deviceExists(deviceId)
        returns (string memory, string memory, DeviceStatus, uint256, uint256)
    {
        bytes32 key = keccak256(bytes(deviceId));
        Device memory d = devices[key];
        return (d.deviceId, d.deviceType, d.status, d.alertCount, d.lastSeen);
    }

    function totalDevices() external view returns (uint256) {
        return deviceKeys.length;
    }
}
