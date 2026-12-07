<?php

declare(strict_types=1);

namespace PrivacyEvidence\Command;

use PrivacyEvidence\Core\ObservationState;
use PrivacyEvidence\Evidence\EvidenceType;
use PrivacyEvidence\Review\ReviewDecision;
use PrivacyEvidence\Review\ReviewMaterial;
use PrivacyEvidence\Review\ReviewerType;
use PrivacyEvidence\Runtime\RuntimeFactory;
use Symfony\Component\Console\Command\Command;
use Symfony\Component\Console\Input\InputArgument;
use Symfony\Component\Console\Input\InputInterface;
use Symfony\Component\Console\Output\OutputInterface;

final class ReviewImportCommand extends Command
{
    public function __construct(private readonly string $projectRoot)
    {
        parent::__construct('review:import');
    }

    protected function configure(): void
    {
        $this
            ->setDescription('Import completed human annotations into the immutable review history.')
            ->addArgument('package', InputArgument::REQUIRED)
            ->addArgument('reviewer-id', InputArgument::REQUIRED);
    }

    protected function execute(InputInterface $input, OutputInterface $output): int
    {
        $path = $input->getArgument('package');
        /** @var mixed $path Symfony InputInterface returns mixed at runtime. */
        $reviewerId = $input->getArgument('reviewer-id');
        /** @var mixed $reviewerId Symfony InputInterface returns mixed at runtime. */

        if (!is_string($path) || $path === '' || !is_file($path)) {
            return Command::INVALID;
        }
        if (!is_string($reviewerId) || $reviewerId === '' || str_starts_with($reviewerId, 'ai:')) {
            return Command::INVALID;
        }

        /** @var mixed $decoded */
        $decoded = json_decode((string) file_get_contents($path), true, flags: JSON_THROW_ON_ERROR);
        if (!is_array($decoded)) {
            return Command::INVALID;
        }

        if (($decoded['testMode'] ?? false) !== false) {
            $output->writeln('<error>Form test packages cannot be imported as human annotations.</error>');

            return Command::INVALID;
        }

        $runId = $decoded['runId'] ?? null;
        $cases = $decoded['cases'] ?? null;
        if (!is_string($runId) || $runId === '' || !is_array($cases)) {
            return Command::INVALID;
        }

        $runtime = RuntimeFactory::create($this->projectRoot);
        if ($runtime->runs->get($runId) === null) {
            $output->writeln('<error>Unknown run.</error>');

            return Command::FAILURE;
        }

        $evidenceById = [];
        foreach ($runtime->observations->evidence($runId) as $evidence) {
            $evidenceById[$evidence->id()] = $evidence;
        }

        // Compute eligibility from local source data, never from reviewer-editable context.
        $sourceCases = [];
        $validatedCases = [];
        foreach ($cases as $submittedCase) {
            if (!is_array($submittedCase)) {
                return Command::INVALID;
            }
            /** @var array<string, mixed> $submittedCase */
            $validatedCases[] = $submittedCase;
            /** @var mixed $submittedId */
            $submittedId = $submittedCase['evidenceId'] ?? null;
            if (!is_string($submittedId) || !isset($evidenceById[$submittedId])) {
                return Command::INVALID;
            }
            $source = $evidenceById[$submittedId];
            $sourceCases[] = [
                'evidenceId' => $source->id(),
                'resourceId' => $source->resourceId,
                'artifactHash' => $source->artifactHash,
                'sourceUrl' => $source->sourceUrl,
                'evidenceType' => $source->type->value,
            ];
        }
        $prepared = (new ReviewMaterial(
            $runtime->observations->resourceRecords($runId),
            $runtime->observations->documentRecords($runId),
            $runtime->artifactDirectory,
        ))->enrich(['cases' => $sourceCases]);
        /** @var list<array<string, mixed>> $preparedCases */
        $preparedCases = $prepared['cases'];
        $eligibility = [];
        foreach ($preparedCases as $preparedCase) {
            /** @var array<string, mixed> $context */
            $context = $preparedCase['reviewContext'];
            /** @var mixed $preparedId */
            $preparedId = $preparedCase['evidenceId'] ?? null;
            if (is_string($preparedId)) {
                $eligibility[$preparedId] = $context['reason'] === null;
            }
        }

        $imported = 0;
        $deferred = [];
        foreach ($validatedCases as $case) {
            /** @var mixed $evidenceId */
            $evidenceId = $case['evidenceId'] ?? null;
            /** @var mixed $typeRaw */
            $typeRaw = $case['evidenceType'] ?? null;
            /** @var mixed $stateRaw */
            $stateRaw = $case['humanState'] ?? null;
            /** @var mixed $rationale */
            $rationale = $case['rationale'] ?? null;

            $sourceEvidence = is_string($evidenceId) ? ($evidenceById[$evidenceId] ?? null) : null;
            if (
                is_string($evidenceId)
                && $sourceEvidence !== null
                && $sourceEvidence->type->value === $typeRaw
                && ($eligibility[$evidenceId] ?? false) === false
                && $stateRaw === null
                && $rationale === null
                && ($case['reviewedAt'] ?? null) === null
            ) {
                $deferred[] = $evidenceId;

                continue;
            }

            if (
                !is_string($evidenceId)
                || !is_string($typeRaw)
                || !is_string($stateRaw)
                || !is_string($rationale)
                || trim($rationale) === ''
            ) {
                return Command::INVALID;
            }

            $sourceEvidence = $evidenceById[$evidenceId] ?? null;
            $type = EvidenceType::tryFrom($typeRaw);
            $state = ObservationState::tryFrom($stateRaw);
            if ($sourceEvidence === null || $type === null || $state === null || $sourceEvidence->type !== $type) {
                return Command::INVALID;
            }

            /** @var mixed $submittedAt */
            $submittedAt = $case['reviewedAt'] ?? null;
            $runtime->reviews->decide(new ReviewDecision(
                runId: $runId,
                evidenceId: $evidenceId,
                type: $type,
                state: $state,
                reviewerType: ReviewerType::Human,
                reviewerId: $reviewerId,
                reviewedAt: is_string($submittedAt) && $submittedAt !== '' ? $submittedAt : gmdate(DATE_ATOM),
                rationale: $rationale,
            ));
            $imported++;
        }

        $output->writeln(json_encode([
            'runId' => $runId,
            'reviewerId' => $reviewerId,
            'imported' => $imported,
            'deferred' => count($deferred),
            'deferredEvidenceIds' => $deferred,
        ], JSON_UNESCAPED_SLASHES | JSON_THROW_ON_ERROR));

        return Command::SUCCESS;
    }
}
