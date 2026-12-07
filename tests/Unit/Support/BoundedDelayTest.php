<?php

declare(strict_types=1);

namespace PrivacyEvidence\Tests\Unit\Support;

use PHPUnit\Framework\Attributes\DataProvider;
use PHPUnit\Framework\TestCase;
use PrivacyEvidence\Support\BoundedDelay;

final class BoundedDelayTest extends TestCase
{
    #[DataProvider('delays')]
    public function testPollingWaitIsClampedToSafeInterval(int $request, int $minimum, int $expected): void
    {
        self::assertSame($expected, BoundedDelay::microseconds($request, $minimum));
    }

    /** @return iterable<array{int,int,int}> */
    public static function delays(): iterable
    {
        yield 'default delay unchanged' => [250, 25, 250_000];
        yield 'minimum enforced' => [0, 100, 100_000];
        yield 'extreme positive delay capped' => [PHP_INT_MAX, 25, 1_000_000];
        yield 'negative treated as minimum' => [-50, 25, 25_000];
        yield 'maximum valid minimum' => [9999, 1000, 1_000_000];
    }

    public function testRejectsInvalidMinimumPollingInterval(): void
    {
        $this->expectException(\InvalidArgumentException::class);

        BoundedDelay::microseconds(100, 1001);
    }
}
