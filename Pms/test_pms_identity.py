
# import pms_json_manager as pms

# QR_CODE = "ld:17;Sr:001260101010112105100002607001973;"

# # 1. Test QR parsing
# apo, serial = pms.parse_sticker(QR_CODE)

# assert apo == "17"
# assert serial == "001260101010112105100002607001973"

# print("PASS: QR parsing")


# # 2. Test that identity fields are mandatory
# builders = [
#     pms.build_serial_no_validation,
#     pms.build_status_validation,
#     pms.build_report_store,
#     pms.get_all_payloads,
# ]

# for builder in builders:
#     try:
#         builder()
#         raise AssertionError(
#             f"FAIL: {builder.__name__} accepted missing identity fields"
#         )
#     except ValueError as e:
#         print(f"PASS: {builder.__name__} rejected missing fields: {e}")


# # 3. Test valid explicit identity values
# serial = "001260101010112105100002607001973"
# apo = "17"
# mac = "00:11:22:33:44:55"

# serial_payload = pms.build_serial_no_validation(
#     device_serial_no=serial,
#     apo_number_id=apo,
#     mac_id=mac
# )

# status_payload = pms.build_status_validation(
#     device_serial_no=serial,
#     apo_number_id=apo,
#     mac_id=mac
# )

# report_payload = pms.build_report_store(
#     device_serial_no=serial,
#     apo_number_id=apo,
#     mac_id=mac
# )

# all_payloads = pms.get_all_payloads(
#     device_serial_no=serial,
#     apo_number_id=apo,
#     mac_id=mac
# )

# print("\nPASS: SerialNoValidation payload generated")
# print("PASS: StatusValidation payload generated")
# print("PASS: ReportStore payload generated")
# print("PASS: All payloads generated")

# print("\nAll identity tests completed successfully.")


from pms_mqtt import PMSMQTTClient

pms = PMSMQTTClient()

qr_code = "ld:17;Sr:001260101010112105100002607001973;"

try:
    result = pms.run_startup_validation(
        device_serial_no=qr_code
    )

    print("\nStartup validation result:")
    print(result)

except Exception as e:
    print("\nEXPECTED/ACTUAL ERROR:", e)