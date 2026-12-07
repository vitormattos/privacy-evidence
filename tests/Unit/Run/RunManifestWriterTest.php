<?php

declare(strict_types=1);

namespace PrivacyEvidence\Tests\Unit\Run;

use PHPUnit\Framework\TestCase;
use PrivacyEvidence\Run\ResearchRun;
use PrivacyEvidence\Run\RunManifestWriter;

final class RunManifestWriterTest extends TestCase
{
    private const UUID = '01a10a29-cf8d-7711-8e6d-ec954e592cc2';

    private function newResearchRun(string $id = self::UUID): ResearchRun
    {
        return new ResearchRun(
            id: $id,
            startedAt: '2026-10-05T12:00:00Z',
            gitCommit: str_repeat('0', 40),
            datasetHash: str_repeat('a', 64),
            protocolVersion: '0.1.0',
            versions: [],
            configuration: [],
        );
    }

    public function testManifestMayOnlyBeWrittenUnderItsRunDirectory(): void
    {
        $root = sys_get_temp_dir() . '/privacy-evidence-manifest-' . bin2hex(random_bytes(4));
        $path = $root . '/' . self::UUID . '/manifest.json';

        try {
            (new RunManifestWriter())->write($this->newResearchRun(), $path);
            self::assertFileExists($path);
            $content = file_get_contents($path);
            self::assertIsString($content);
            $decoded = json_decode($content, true, flags: JSON_THROW_ON_ERROR);
            self::assertIsArray($decoded);
            self::assertSame(self::UUID, $decoded['id'] ?? null);
        } finally {
            @unlink($path);
            @rmdir(dirname($path));
            @rmdir($root);
        }
    }

    public function testRejectsRunDirectoryMismatchBeforeCreatingFiles(): void
    {
        $writer = new RunManifestWriter();
        $wrong = sys_get_temp_dir() . '/unexpected-run/manifest.json';

        $this->expectException(\InvalidArgumentException::class);
        $writer->write($this->newResearchRun(), $wrong);
    }

    public function testRejectsTraversalEvenWithCorrectFinalDirectory(): void
    {
        $writer = new RunManifestWriter();
        $wrong = '/tmp/../etc/' . self::UUID . '/manifest.json';

        $this->expectException(\InvalidArgumentException::class);
        $writer->write($this->newResearchRun(), $wrong);
    }

    public function testRejectsNoncanonicalRunIdentifier(): void
    {
        $writer = new RunManifestWriter();
        $invalid = '../traversal';

        $this->expectException(\InvalidArgumentException::class);
        $writer->write($this->newResearchRun($invalid), '/tmp/' . $invalid . '/manifest.json');
    }
}
