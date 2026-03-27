"""
Seed data for 5 lenders extracted from their PDF guidelines.
Source of truth: the original PDF documents provided with the assignment.
"""

from sqlalchemy import select, func

from app.database import async_session
from app.models.lender import Lender, LenderProgram, LenderTier


LENDERS = [
    # ============================
    # 1. STEARNS BANK
    # ============================
    {
        "name": "Stearns Bank",
        "slug": "stearns-bank",
        "description": "Equipment Finance - Credit Box guidelines with tier-based qualification",
        "excluded_states": [],
        "excluded_industries": [
            "gaming_gambling", "hazmat", "oil_gas", "msb", "adult_entertainment",
            "non_essential_use", "foreign_country", "weapons_firearms",
            "beauty_tanning_salons", "tattoo_piercing", "aesthetic",
            "real_estate", "otr", "restaurants", "car_wash",
        ],
        "excluded_equipment": [],
        "requires_us_citizen": False,
        "programs": [
            {
                "name": "Standard (with PayNet)",
                "slug": "standard-paynet",
                "description": "Standard program requiring both FICO and PayNet scores with personal guarantee",
                "program_type": "standard",
                "priority": 10,
                "eligibility_criteria": {
                    "requires_paynet": True,
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "Tier 1",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 725,
                            "min_paynet": 685,
                            "min_tib_years": 3,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 2",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 710,
                            "min_paynet": 675,
                            "min_tib_years": 3,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 3",
                        "rank": 3,
                        "criteria": {
                            "min_fico": 700,
                            "min_paynet": 665,
                            "min_tib_years": 2,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                ],
            },
            {
                "name": "No PayNet",
                "slug": "no-paynet",
                "description": "For applicants without PayNet score — higher FICO and TIB requirements",
                "program_type": "standard",
                "priority": 5,
                "eligibility_criteria": {
                    "requires_paynet": False,
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "Tier 1",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 735,
                            "min_tib_years": 5,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 2",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 720,
                            "min_tib_years": 3,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 3",
                        "rank": 3,
                        "criteria": {
                            "min_fico": 710,
                            "min_tib_years": 2,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                ],
            },
            {
                "name": "Corp Only",
                "slug": "corp-only",
                "description": "Corporate-only program — no personal guarantee, PayNet-based qualification",
                "program_type": "corp_only",
                "priority": 3,
                "eligibility_criteria": {
                    "requires_personal_guarantee": False,
                },
                "tiers": [
                    {
                        "name": "Tier 1",
                        "rank": 1,
                        "criteria": {
                            "min_paynet": 700,
                            "min_tib_years": 10,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 2",
                        "rank": 2,
                        "criteria": {
                            "min_paynet": 690,
                            "min_tib_years": 5,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                    {
                        "name": "Tier 3",
                        "rank": 3,
                        "criteria": {
                            "min_paynet": 680,
                            "min_tib_years": 5,
                            "no_bankruptcy": True,
                            "max_bankruptcy_years": 7,
                        },
                    },
                ],
            },
        ],
    },

    # ============================
    # 2. APEX COMMERCIAL CAPITAL
    # ============================
    {
        "name": "Apex Commercial Capital",
        "slug": "apex-commercial",
        "description": "Equipment Finance with Standard, Medical, and A+ programs",
        "excluded_states": ["CA", "NV", "ND", "VT"],
        "excluded_industries": [
            "cannabis", "casino_gambling", "churches_nonprofits",
            "petroleum_oil_gas", "trucking",
        ],
        "excluded_equipment": [
            "aircrafts_boats", "atms", "audio_visual", "copiers",
            "electric_vehicles", "fad_medical", "furniture", "kiosks",
            "leasehold_improvements", "logging_equipment", "nail_salons",
            "signage", "tanning_beds", "sale_leasebacks",
        ],
        "requires_us_citizen": False,
        "programs": [
            {
                "name": "Standard A Rate",
                "slug": "standard-a",
                "description": "App-only up to $200,000 — best rates for strong credit",
                "program_type": "standard",
                "priority": 10,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "A Rate",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 700,
                            "min_paynet": 660,
                            "min_tib_years": 5,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 500000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "min_revolving_available_pct": 50,
                            "max_collateral_age_years": 15,
                            "no_private_party_sale": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 7.75},
                                {"min": 50000, "max": 500000, "rate_pct": 7.25},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "Standard B Rate",
                "slug": "standard-b",
                "description": "App-only up to $100,000 — mid-tier credit",
                "program_type": "standard",
                "priority": 8,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "B Rate",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 670,
                            "min_paynet": 650,
                            "min_tib_years": 3,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 250000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "min_revolving_available_pct": 50,
                            "max_collateral_age_years": 15,
                            "no_private_party_sale": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 8.75},
                                {"min": 50000, "max": 250000, "rate_pct": 8.25},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "Standard C Rate",
                "slug": "standard-c",
                "description": "Lower credit tier with additional documentation requirements",
                "program_type": "standard",
                "priority": 5,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "C Rate",
                        "rank": 3,
                        "criteria": {
                            "min_fico": 640,
                            "min_paynet": 640,
                            "min_tib_years": 2,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 100000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "max_collateral_age_years": 15,
                            "no_private_party_sale": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 12.00},
                                {"min": 50000, "max": 100000, "rate_pct": 11.00},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "Medical Program",
                "slug": "medical",
                "description": "Specialized program for licensed medical practitioners",
                "program_type": "medical",
                "priority": 12,
                "eligibility_criteria": {
                    "requires_medical_license": True,
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "Medical A Rate",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 700,
                            "min_tib_years": 5,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 500000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "min_revolving_available_pct": 50,
                            "requires_medical_license": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 7.25},
                                {"min": 50000, "max": 500000, "rate_pct": 7.00},
                            ]
                        },
                    },
                    {
                        "name": "Medical B Rate",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 670,
                            "min_tib_years": 2,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 250000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "min_revolving_available_pct": 50,
                            "requires_medical_license": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 8.00},
                                {"min": 50000, "max": 250000, "rate_pct": 7.50},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "A+ Program",
                "slug": "a-plus",
                "description": "Best rates for select industries with newer equipment",
                "program_type": "standard",
                "priority": 15,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                    "eligible_industries": [
                        "arbor_landscaping", "automotive_repair", "construction",
                        "commercial_cleaning", "forklifts", "industrial_machinery",
                        "machine_tools", "medical_dental_vet", "vocational_trucks",
                        "waste_management",
                    ],
                },
                "tiers": [
                    {
                        "name": "A+ Rate",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 720,
                            "min_paynet": 670,
                            "min_tib_years": 5,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 500000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "min_revolving_available_pct": 50,
                            "max_collateral_age_years": 5,
                            "no_private_party_sale": True,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 10000, "max": 49999, "rate_pct": 6.75},
                                {"min": 50000, "max": 500000, "rate_pct": 6.50},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "Corp Only",
                "slug": "corp-only",
                "description": "Corporate-only — 5yr TIB, $3MM revenue, no PG required",
                "program_type": "corp_only",
                "priority": 7,
                "eligibility_criteria": {
                    "requires_personal_guarantee": False,
                },
                "tiers": [
                    {
                        "name": "Corp Rate",
                        "rank": 1,
                        "criteria": {
                            "min_tib_years": 5,
                            "min_annual_revenue": 3000000,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 500000,
                            "min_term_months": 24,
                            "max_term_months": 60,
                            "comparable_credit_pct": 75,
                        },
                        "rate_info": {"flat_rate_pct": 7.00},
                    },
                ],
            },
        ],
    },

    # ============================
    # 3. ADVANTAGE+ FINANCING
    # ============================
    {
        "name": "Advantage+ Financing",
        "slug": "advantage-plus",
        "description": "Non-trucking applications up to $75,000 — A to B- credit",
        "excluded_states": [],
        "excluded_industries": ["trucking"],
        "excluded_equipment": [],
        "requires_us_citizen": True,
        "programs": [
            {
                "name": "Standard",
                "slug": "standard",
                "description": "Non-trucking up to $75K with personal guarantee",
                "program_type": "standard",
                "priority": 10,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                    "is_startup_eligible": True,
                },
                "tiers": [
                    {
                        "name": "Standard",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 680,
                            "min_tib_years": 3,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 75000,
                            "max_term_months": 60,
                            "min_down_payment_pct": 10,
                            "no_bankruptcy": True,
                            "no_tax_liens": True,
                            "no_judgements": True,
                            "no_foreclosures": True,
                            "no_repossessions": True,
                            "no_collections_recent": True,
                            "min_industry_experience_years": 3,
                        },
                    },
                    {
                        "name": "Startup",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 700,
                            "min_loan_amount": 10000,
                            "max_loan_amount": 75000,
                            "max_term_months": 60,
                            "min_down_payment_pct": 20,
                            "no_bankruptcy": True,
                            "no_tax_liens": True,
                            "no_judgements": True,
                            "no_foreclosures": True,
                            "no_repossessions": True,
                            "no_collections_recent": True,
                            "is_startup_eligible": True,
                            "min_industry_experience_years": 3,
                        },
                    },
                ],
            },
        ],
    },

    # ============================
    # 4. CITIZENS BANK
    # ============================
    {
        "name": "Citizens Bank",
        "slug": "citizens-bank",
        "description": "Equipment Finance Program 2025 — trucks, construction, and general equipment",
        "excluded_states": ["CA"],
        "excluded_industries": ["cannabis"],
        "excluded_equipment": ["sale_leasebacks"],
        "requires_us_citizen": True,
        "programs": [
            {
                "name": "Tier 1 - General Program",
                "slug": "tier-1-general",
                "description": "$75,000 all-in total relationship — standard application-only",
                "program_type": "standard",
                "priority": 10,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                    "requires_homeownership": True,
                },
                "tiers": [
                    {
                        "name": "Tier 1",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 700,
                            "min_tib_years": 2,
                            "max_loan_amount": 75000,
                            "requires_homeownership": True,
                            "no_sale_leaseback": True,
                            "no_refinance": True,
                            "max_bankruptcy_years": 5,
                        },
                    },
                ],
            },
            {
                "name": "Tier 2 - Startup Program",
                "slug": "tier-2-startup",
                "description": "$50,000 all-in — for startups or CDL operators",
                "program_type": "startup",
                "priority": 5,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                    "requires_homeownership": True,
                    "is_startup_eligible": True,
                },
                "tiers": [
                    {
                        "name": "Tier 2 Startup",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 700,
                            "max_loan_amount": 50000,
                            "requires_homeownership": True,
                            "min_industry_experience_years": 5,
                            "no_sale_leaseback": True,
                            "no_refinance": True,
                            "max_bankruptcy_years": 5,
                        },
                    },
                ],
            },
            {
                "name": "Tier 2 - Non-Homeowner Program",
                "slug": "tier-2-non-homeowner",
                "description": "$50,000 all-in — non-homeowner with 5yr at residence, 2yr TIB",
                "program_type": "standard",
                "priority": 4,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "Tier 2 Non-Homeowner",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 700,
                            "min_tib_years": 2,
                            "max_loan_amount": 50000,
                            "min_years_at_residence": 5,
                            "no_sale_leaseback": True,
                            "no_refinance": True,
                            "max_bankruptcy_years": 5,
                        },
                    },
                ],
            },
            {
                "name": "Tier 3 - Full Financials",
                "slug": "tier-3-full-financials",
                "description": "$75,000 - $1,000,000 with full financial documentation",
                "program_type": "standard",
                "priority": 2,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "Tier 3",
                        "rank": 3,
                        "criteria": {
                            "min_fico": 700,
                            "min_loan_amount": 75000,
                            "max_loan_amount": 1000000,
                            "no_sale_leaseback": True,
                            "no_refinance": True,
                            "max_bankruptcy_years": 5,
                        },
                    },
                ],
            },
        ],
    },

    # ============================
    # 5. FALCON EQUIPMENT FINANCE
    # ============================
    {
        "name": "Falcon Equipment Finance",
        "slug": "falcon-ef",
        "description": "Rates & Programs — A through E credit ratings, trucking specialization",
        "excluded_states": [],
        "excluded_industries": [],
        "excluded_equipment": [],
        "requires_us_citizen": False,
        "programs": [
            {
                "name": "Standard Program",
                "slug": "standard",
                "description": "General equipment financing — credit ratings A through E",
                "program_type": "standard",
                "priority": 10,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                },
                "tiers": [
                    {
                        "name": "A Credit",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 740,
                            "min_paynet": 700,
                            "min_tib_years": 3,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 350000,
                            "comparable_credit_pct": 70,
                            "max_bankruptcy_years": 15,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 9.00},
                                {"min": 50001, "max": 150000, "rate_pct": 8.25},
                                {"min": 150001, "max": 350000, "rate_pct": 7.75},
                            ]
                        },
                    },
                    {
                        "name": "B Credit",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 710,
                            "min_paynet": 680,
                            "min_tib_years": 3,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 350000,
                            "comparable_credit_pct": 70,
                            "max_bankruptcy_years": 15,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 9.75},
                                {"min": 50001, "max": 150000, "rate_pct": 9.00},
                                {"min": 150001, "max": 350000, "rate_pct": 8.25},
                            ]
                        },
                    },
                    {
                        "name": "C Credit",
                        "rank": 3,
                        "criteria": {
                            "min_fico": 680,
                            "min_paynet": 660,
                            "min_tib_years": 3,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 250000,
                            "comparable_credit_pct": 70,
                            "max_bankruptcy_years": 15,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 10.50},
                                {"min": 50001, "max": 150000, "rate_pct": 10.00},
                                {"min": 150001, "max": 250000, "rate_pct": 9.00},
                            ]
                        },
                    },
                    {
                        "name": "D Credit",
                        "rank": 4,
                        "criteria": {
                            "min_fico": 660,
                            "min_paynet": 640,
                            "min_tib_years": 3,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 250000,
                            "comparable_credit_pct": 70,
                            "max_bankruptcy_years": 15,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 11.75},
                                {"min": 50001, "max": 150000, "rate_pct": 11.00},
                                {"min": 150001, "max": 250000, "rate_pct": 10.00},
                            ]
                        },
                    },
                    {
                        "name": "E Credit",
                        "rank": 5,
                        "criteria": {
                            "min_fico": 640,
                            "min_paynet": 620,
                            "min_tib_years": 3,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 250000,
                            "comparable_credit_pct": 70,
                            "max_bankruptcy_years": 15,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 13.75},
                                {"min": 50001, "max": 150000, "rate_pct": 13.00},
                                {"min": 150001, "max": 250000, "rate_pct": 12.00},
                            ]
                        },
                    },
                ],
            },
            {
                "name": "Trucking Program",
                "slug": "trucking",
                "description": "Specialized trucking — A/B credits only, stricter requirements",
                "program_type": "trucking",
                "priority": 8,
                "eligibility_criteria": {
                    "requires_personal_guarantee": True,
                    "requires_trucking_industry": True,
                },
                "tiers": [
                    {
                        "name": "Trucking A",
                        "rank": 1,
                        "criteria": {
                            "min_fico": 740,
                            "min_paynet": 700,
                            "min_tib_years": 5,
                            "min_num_trucks": 5,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 250000,
                            "comparable_credit_pct": 70,
                            "max_collateral_age_years": 10,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 9.00},
                                {"min": 50001, "max": 150000, "rate_pct": 8.25},
                                {"min": 150001, "max": 250000, "rate_pct": 7.75},
                            ]
                        },
                    },
                    {
                        "name": "Trucking B",
                        "rank": 2,
                        "criteria": {
                            "min_fico": 710,
                            "min_paynet": 680,
                            "min_tib_years": 5,
                            "min_num_trucks": 5,
                            "min_loan_amount": 15000,
                            "max_loan_amount": 250000,
                            "comparable_credit_pct": 70,
                            "max_collateral_age_years": 10,
                        },
                        "rate_info": {
                            "ranges": [
                                {"min": 15000, "max": 50000, "rate_pct": 9.75},
                                {"min": 50001, "max": 150000, "rate_pct": 9.00},
                                {"min": 150001, "max": 250000, "rate_pct": 8.25},
                            ]
                        },
                    },
                ],
            },
        ],
    },
]


async def seed_if_empty():
    """Seed the database with lender data if no lenders exist."""
    async with async_session() as db:
        result = await db.execute(select(func.count()).select_from(Lender))
        count = result.scalar()
        if count and count > 0:
            return

        for lender_data in LENDERS:
            programs_data = lender_data.pop("programs", [])
            lender = Lender(**lender_data)

            for prog_data in programs_data:
                tiers_data = prog_data.pop("tiers", [])
                program = LenderProgram(**prog_data)

                for tier_data in tiers_data:
                    tier = LenderTier(**tier_data)
                    program.tiers.append(tier)

                lender.programs.append(program)

            db.add(lender)

        await db.commit()
