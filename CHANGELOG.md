# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.11] - 2026-12-10

### Fixed
- ingest-alarms and update: keep commas inside double-quoted APM alert identifiers instead of splitting them. `""` inside quotes is a literal quote, and malformed quoting is reported instead of changing the identifier. Unquoted input is parsed as before.
- ingest-alarms: confirm the parsed APM alert identifiers before continuing, and list them numbered in the summaries.

## [1.0.10] - 2026-10-29

### Added
- Add `setup-apm --generate-template-only` to write the APM CloudFormation template and its parameters file to disk without creating a stack. Set the path with `--output-template` (`-o`) and the template format with `--format json` or `--format yaml`.

### Changed
- Bump cryptography version from 48.0.1 to 50.0.0

## [1.0.9] - 2026-07-13

### Changed
- Added support for PagerDuty (APM provider)
- Handle flat/camelCase Dynatrace webhook payloads in transform Lambda
- Add progress feedback for alarm generation; remove Lambda@Edge region denylist
- Show customer-facing displayId instead of internal caseId
- Bump cryptography version from 46.0.7 to 48.0.1 
- Prevent Lambda@Edge metric scan from hanging on outaged regions

## [1.0.8] - 2026-05-20

### Changed
- Add language_preference field to WorkloadOnboard
- Add language preference prompt to register-workload flow
- Add language_preference support to unattended workload registration
- Add language_preference to workflows and support case docs

## [1.0.7] - 2026-04-27

### Changed
- Address alarm bugs, documenttation updates, and cryptography version bump
- Reorder IAM policy options to recommend least privilege first

## [1.0.6] - 2026-04-02

### Changed
- implement alarm fixes and documentation updates
- Fixing link to appendix file

## [1.0.5] - 2026-03-03

### Changed
- MSK, OpenSearch, EMR, ApiGatewayV2, Grafana OSS support, UX enhancements, dependency bumps
- Adding past CHANGELOG and updating auto_release workflow

## [1.0.4] - 2026-02-16

### Added
- Add update-workload command for modifying existing workload configurations
- Bulk and range selection support for alarm discovery

## [1.0.3] - 2026-01-26

### Added
- Support for Lambda@Edge alarm creation
- CONDITIONAL metric validation for alarm creation
- Issue templates to the repository
- Secret scanning GitHub action

### Changed
- Updated documentation for alarm creation
- Updated Slack notifications workflow configuration

### Fixed
- Fixed link in CloudWatch Alarm Creation documentation

## [1.0.2] - 2026-01-05

### Added
- Route53 HealthCheckStatus alarm support
- EndpointUnhealthyENICount alarm support

### Changed
- Updated APM EventBridge regex patterns

## [1.0.1] - 2025-12-15

### Added
- Initial release of IDR CLI

### Fixed
- Support Case CTI handling
- ALB alarm definitions
- Documentation updates and formatting improvements

## [1.0.0] - 2025-11-17

### Added
- Initial release of AWS IDR Customer CLI
