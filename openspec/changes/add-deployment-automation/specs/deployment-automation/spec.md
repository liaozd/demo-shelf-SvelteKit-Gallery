# Spec Delta

## Purpose

Publishes the gallery site automatically to a public demo host and to container registries, and provides a one-command manual deployment to a self-hosted Nginx server, with all deployment secrets kept out of version control.

## ADDED Requirements

### Requirement: Automatic site publishing on push to main
The system SHALL automatically build the static site and publish it to GitHub Pages whenever a commit is pushed to `main`, without any manual build or upload step.

#### Scenario: Push to main publishes the demo site
- **WHEN** a commit is pushed to the `main` branch
- **THEN** a workflow builds the static site and publishes it to GitHub Pages, and the public demo URL serves the new build after the workflow completes

#### Scenario: Failed build does not publish
- **WHEN** the site build fails during the publishing workflow
- **THEN** the workflow fails visibly and the previously published site remains live

### Requirement: Container image publishing on version tags
The system SHALL build the Docker image and push it to GHCR whenever a tag matching `v*` is pushed, using only the workflow's built-in token.

#### Scenario: Version tag publishes an image
- **WHEN** a tag matching `v*` is pushed to the repository
- **THEN** the Docker image is built from the repository and pushed to GHCR, tagged with the version and `latest`

### Requirement: One-command server deployment
The system SHALL provide a script that, in one invocation, generates the gallery, builds the static site, and publishes it to a configured Nginx host over rsync by uploading to a timestamped release directory and then atomically switching a `current` symlink.

#### Scenario: Successful deployment
- **WHEN** the deploy script is run with valid deployment configuration
- **THEN** the gallery is generated, the site is built, the new build is uploaded to a new timestamped release directory on the host, and the `current` symlink is switched atomically to the new release

#### Scenario: Dry run makes no changes
- **WHEN** the deploy script is run with the dry-run option
- **THEN** transfers are previewed and neither the remote release directory nor the `current` symlink is modified

### Requirement: Deployment secrets stay out of version control
The system SHALL read deployment configuration (host, user, port, remote path, SSH key path) from a local `.env.deploy` file that is ignored by git, SHALL ship a placeholder `.env.deploy.example` template, and SHALL ignore SSH private key files (including `*.pem` and `*.key`) in `.gitignore` and `.dockerignore`. CI workflows SHALL authenticate only with the built-in token and SHALL NOT require repository secrets for deployment.

#### Scenario: Missing configuration aborts safely
- **WHEN** the deploy script is run without a `.env.deploy` file or with required values missing
- **THEN** the script exits with a clear error before generating, building, or transferring anything

#### Scenario: Secrets are never tracked
- **WHEN** a deploy environment file or SSH key file matching the ignore patterns exists in the working tree
- **THEN** git does not track it and Docker image builds do not copy it
